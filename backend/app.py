from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

import os
import uuid
import time

from werkzeug.utils import secure_filename

from src.document.document_processor import (
    extract_text,
    chunk_text
)

from src.document.image_processor import (
    extract_images_from_pdf
)

from src.document.table_processor import (
    extract_tables_from_pdf
)

from src.retrieval.index_multimodal import (
    index_multimodal_document
)

from src.retrieval.search_multimodal import (
    search_multimodal
)

from src.reranking.reranker import (
    Reranker
)

from src.verification.nli_verifier import (
    NLIVerifier
)

from src.confidence.confidence_score import (
    ConfidenceCalculator
)

from src.generation.groq_llm import (
    generate_answer
)


app = Flask(__name__)

CORS(app)


BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

UPLOAD_FOLDER = os.path.join(
    BASE_DIR,
    "uploads"
)

ALLOWED_EXTENSIONS = {
    "pdf",
    "docx",
    "txt"
}


MAX_FILE_SIZE = (
    20 * 1024 * 1024
)


os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)


documents = {}

analysis_history = {}


reranker = Reranker()

verifier = NLIVerifier()

confidence_calculator = (
    ConfidenceCalculator(
        threshold=0.34
    )
)


def allowed_file(
    filename
):

    return (

        "." in filename

        and

        filename.rsplit(
            ".",
            1
        )[1].lower()
        in ALLOWED_EXTENSIONS

    )


def generate_document_id():

    return str(
        uuid.uuid4()
    )[:8]


@app.route(
    "/api/documents/upload",
    methods=["POST"]
)
def upload_document():

    try:

        if "file" not in request.files:

            return jsonify({

                "error":
                    "No file provided"

            }), 400


        file = request.files[
            "file"
        ]


        if file.filename == "":

            return jsonify({

                "error":
                    "No file selected"

            }), 400


        if not allowed_file(
            file.filename
        ):

            return jsonify({

                "error":
                    "File type not allowed"

            }), 400


        if (

            request.content_length

            and

            request.content_length
            > MAX_FILE_SIZE

        ):

            return jsonify({

                "error":
                    "File too large"

            }), 400


        filename = secure_filename(
            file.filename
        )


        document_id = (
            generate_document_id()
        )


        file_path = os.path.join(

            UPLOAD_FOLDER,

            f"{document_id}_{filename}"

        )


        file.save(
            file_path
        )


        print(
            f"Processing document: "
            f"{filename}"
        )


        text = extract_text(
            file_path
        )


        if not text.strip():

            return jsonify({

                "error":
                    "Could not extract text"

            }), 400


        chunks = chunk_text(
            text
        )


        print(
            f"Created "
            f"{len(chunks)} "
            f"text chunks"
        )


        images = []

        tables = []


        if filename.lower().endswith(
            ".pdf"
        ):

            print(
                "Extracting images..."
            )

            images = (
                extract_images_from_pdf(

                    file_path,

                    document_id

                )
            )


            print(

                f"Extracted "
                f"{len(images)} images"

            )


            print(
                "Extracting tables..."
            )


            tables = (
                extract_tables_from_pdf(

                    file_path

                )
            )


            print(

                f"Extracted "
                f"{len(tables)} tables"

            )


        print(
            "Indexing multimodal document..."
        )


        index_info = (
            index_multimodal_document(

                document_id,

                chunks,

                tables,

                images

            )
        )


        documents[
            document_id
        ] = {

            "filename":
                filename,

            "file_path":
                file_path,

            "status":
                "Ready",

            "chunks":
                len(chunks),

            "tables":
                len(tables),

            "images":
                len(images),

            "namespace":
                index_info[
                    "namespace"
                ],

            "processed_at":
                time.time()

        }


        analysis_history[
            document_id
        ] = []


        return jsonify({

            "document_id":
                document_id,

            "filename":
                filename,

            "status":
                "processed",

            "chunks":
                len(chunks),

            "tables":
                len(tables),

            "images":
                len(images)

        })


    except Exception as e:

        print(e)

        return jsonify({

            "error":
                str(e)

        }), 500


@app.route(
    "/api/documents/<document_id>/analyze",
    methods=["POST"]
)
def analyze_document(
    document_id
):

    try:

        if document_id not in documents:

            return jsonify({

                "error":
                    "Document not found"

            }), 404


        data = request.json


        if (

            not data

            or

            "claim" not in data

        ):

            return jsonify({

                "error":
                    "No claim provided"

            }), 400


        claim = data[
            "claim"
        ]


        print(
            f"Searching document "
            f"{document_id}"
        )


        retrieval_results = (
            search_multimodal(

                claim,

                document_id,

                top_k=20

            )
        )


        print(
            "Reranking evidence..."
        )


        top_evidence = (
            reranker.rerank(

                claim,

                retrieval_results,

                top_k=5

            )
        )


        if not top_evidence:

            return jsonify({

                "claim":
                    claim,

                "verdict":
                    "INSUFFICIENT",

                "answer":
                    "No relevant evidence was found.",

                "confidence":
                    0.0,

                "decision":
                    "ABSTAIN",

                "evidence":
                    []

            })


        print(
            "Generating answer..."
        )


        generation_result = (
            generate_answer(

                claim,

                top_evidence

            )
        )


        verdict = (
            generation_result.get(

                "verdict",

                "INSUFFICIENT"

            )
        )


        answer = (
            generation_result.get(

                "answer",

                ""

            )
        )


        evidence_ids = (
            generation_result.get(

                "evidence_ids",

                []

            )
        )


        evidence_text = [

            item[
                "metadata"
            ][
                "text"
            ]

            for item
            in top_evidence

        ]


        print(
            "Running NLI verification..."
        )


        nli_probabilities = (
            verifier.verify(

                claim,

                evidence_text

            )
        )


        reranker_scores = [

            item[
                "reranker_score"
            ]

            for item
            in top_evidence

        ]


        confidence_result = (
            confidence_calculator.calculate(

                reranker_scores=
                    reranker_scores,

                nli_probabilities=
                    nli_probabilities,

                gpt_verdict=
                    verdict

            )
        )


        confidence = float(

            confidence_result[
                "confidence"
            ]

        )


        decision = (
            confidence_result[
                "decision"
            ]
        )


        evidence = []


        for i, item in enumerate(
            top_evidence
        ):

            probs = (
                nli_probabilities[i]
            )


            metadata = (
                item[
                    "metadata"
                ]
            )


            evidence.append({

                "id":
                    item["id"],

                "type":
                    metadata.get(
                        "type",
                        "text"
                    ),

                "text":
                    metadata.get(
                        "text",
                        ""
                    ),

                "page":
                    metadata.get(
                        "page"
                    ),

                "image_path":
                    metadata.get(
                        "image_path"
                    ),

                "reranker_score":
                    item[
                        "reranker_score"
                    ],

                "nli_label":

                    [

                        "CONTRADICTION",

                        "ENTAILMENT",

                        "NEUTRAL"

                    ][

                        int(
                            probs.argmax()
                            .item()
                        )

                    ],

                "contradiction":
                    float(
                        probs[0].item()
                    ),

                "entailment":
                    float(
                        probs[1].item()
                    ),

                "neutral":
                    float(
                        probs[2].item()
                    )

            })


        history_entry = {

            "claim":
                claim,

            "verdict":
                verdict,

            "confidence":
                confidence,

            "decision":
                decision,

            "timestamp":
                time.time()

        }


        analysis_history[
            document_id
        ].insert(

            0,

            history_entry

        )


        return jsonify({

            "claim":
                claim,

            "verdict":
                verdict,

            "answer":
                answer,

            "confidence":
                confidence,

            "decision":
                decision,

            "evidence":
                evidence,

            "evidence_ids":
                evidence_ids,

            "confidence_breakdown": {

                "reranker_relevance":
                    confidence_result[
                        "reranker_score"
                    ],

                "nli_support":
                    confidence_result[
                        "nli_support"
                    ],

                "gpt_score":
                    confidence_result[
                        "gpt_score"
                    ]

            }

        })


    except Exception as e:

        print(e)

        return jsonify({

            "error":
                str(e)

        }), 500


@app.route(
    "/api/documents/<document_id>",
    methods=["GET"]
)
def get_document(
    document_id
):

    if document_id not in documents:

        return jsonify({

            "error":
                "Document not found"

        }), 404


    document = documents[
        document_id
    ]


    return jsonify({

        "filename":
            document[
                "filename"
            ],

        "status":
            document[
                "status"
            ],

        "chunks":
            document[
                "chunks"
            ],

        "tables":
            document.get(
                "tables",
                0
            ),

        "images":
            document.get(
                "images",
                0
            )

    })


@app.route(
    "/api/documents/<document_id>/history",
    methods=["GET"]
)
def get_history(
    document_id
):

    if document_id not in analysis_history:

        return jsonify([])


    return jsonify(

        analysis_history[
            document_id
        ]

    )
    
@app.route(
    "/api/images/<filename>",
    methods=["GET"]
)
def serve_image(filename):

    image_folder = os.path.join(
        UPLOAD_FOLDER,
        "images"
    )

    return send_from_directory(
        image_folder,
        filename
    )


if __name__ == "__main__":

    app.run(

        debug=True,

        port=5000

    )