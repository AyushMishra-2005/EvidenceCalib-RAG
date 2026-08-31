import os

from PIL import Image

from dotenv import load_dotenv
from google import genai


load_dotenv()


class ImageCaptioner:

    def __init__(self):

        self.model_name = (
            "gemini-3.6-flash"
        )

        api_key = os.getenv(
            "GEMINI_API_KEY"
        )

        if not api_key:

            raise RuntimeError(
                "GEMINI_API_KEY is not set "
                "in the .env file."
            )

        print(
            f"Loading vision model: "
            f"{self.model_name}"
        )

        self.client = genai.Client(
            api_key=api_key
        )

        print(
            "Gemini image analyzer "
            "initialized successfully"
        )


    def generate_caption(
        self,
        image_path
    ):

        print(
            f"Analyzing image with Gemini: "
            f"{image_path}"
        )


        image = Image.open(
            image_path
        ).convert("RGB")


        prompt = (
            "Analyze this image for a multimodal RAG system. "
            "Describe only visible, factual information. "
            "For diagrams, include important labels, components, "
            "connections, inputs, outputs, and repeated blocks. "
            "For charts, include title, axes, values, and key trends. "
            "Preserve important technical terms and symbols accurately. "
            "Do not guess, hallucinate, or add outside knowledge. "
            "Do not use markdown, bullet points, or unnecessary special characters. "
            "Generate a complete, information dense description in "
            "a maximum of 80 words, optimized for semantic retrieval."
        )


        try:

            response = (
                self.client.models.generate_content(

                    model=self.model_name,

                    contents=[
                        prompt,
                        image
                    ]
                )
            )


            description = (
                response.text
                if response.text
                else ""
            )


            description = (
                description.strip()
            )


            if not description:

                raise RuntimeError(
                    "Gemini returned an empty "
                    "image description."
                )


            print(
                f"Image description: "
                f"{description}"
            )


            return description


        except Exception as e:

            print(
                f"Gemini image analysis failed: "
                f"{e}"
            )

            raise