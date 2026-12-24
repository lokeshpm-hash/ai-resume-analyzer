from pathlib import Path
import pymupdf


def read_resume(file_content, filename):

    extension = Path(filename).suffix.lower()

    if extension == ".txt":

        return file_content.decode("utf-8-sig")

    elif extension == ".pdf":

        resume_text = ""

        with pymupdf.open(
            stream=file_content,
            filetype="pdf"
        ) as document:

            for page in document:

                resume_text += page.get_text() + "\n"

        return resume_text

    else:

        raise ValueError("Unsupported file format")