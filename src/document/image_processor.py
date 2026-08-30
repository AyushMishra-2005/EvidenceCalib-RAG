import os
import fitz


def extract_images_from_pdf(
    file_path,
    document_id,
    output_folder="backend/uploads/images"
):

    os.makedirs(
        output_folder,
        exist_ok=True
    )

    pdf = fitz.open(file_path)

    images = []

    image_counter = 0

    for page_number, page in enumerate(pdf):

        page_images = page.get_images(
            full=True
        )

        for image_info in page_images:

            xref = image_info[0]

            try:

                base_image = pdf.extract_image(
                    xref
                )

                image_bytes = base_image[
                    "image"
                ]

                extension = base_image[
                    "ext"
                ]

                image_filename = (
                    f"{document_id}_"
                    f"image_{image_counter}."
                    f"{extension}"
                )

                image_path = os.path.join(
                    output_folder,
                    image_filename
                )

                with open(
                    image_path,
                    "wb"
                ) as image_file:

                    image_file.write(
                        image_bytes
                    )

                images.append({

                    "image_id":
                        image_counter,

                    "page":
                        page_number + 1,

                    "path":
                        image_path

                })

                image_counter += 1

            except Exception as e:

                print(
                    f"Could not extract "
                    f"image on page "
                    f"{page_number + 1}: {e}"
                )

    pdf.close()

    return images