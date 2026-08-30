import pdfplumber


def extract_tables_from_pdf(
    file_path
):

    tables = []

    with pdfplumber.open(
        file_path
    ) as pdf:

        table_counter = 0

        for page_number, page in enumerate(
            pdf.pages
        ):

            page_tables = (
                page.extract_tables()
            )

            for table in page_tables:

                if not table:
                    continue

                rows = []

                for row in table:

                    if not row:
                        continue

                    cleaned_row = [

                        str(cell).strip()
                        if cell is not None
                        else ""

                        for cell in row

                    ]

                    rows.append(
                        cleaned_row
                    )

                if not rows:
                    continue

                text = convert_table_to_text(
                    rows
                )

                tables.append({

                    "table_id":
                        table_counter,

                    "page":
                        page_number + 1,

                    "text":
                        text

                })

                table_counter += 1

    return tables


def convert_table_to_text(
    rows
):

    lines = []

    for row in rows:

        line = " | ".join(row)

        lines.append(
            line
        )

    return "\n".join(lines)