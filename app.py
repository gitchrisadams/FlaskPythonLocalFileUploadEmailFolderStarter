from flask import Flask, render_template, redirect, request, send_from_directory
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
# app.config["UPLOAD_DIRECTORY"] = "uploads/"
app.config["DOCUMENTS_DIRECTORY"] = "uploads/documents/"
app.config["IMAGES_DIRECTORY"] = "uploads/images/"

app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB
app.config["ALLOWED_IMAGE_EXTENSIONS"] = [".jpg", ".jpeg", ".png", ".gif"]

app.config["ALLOWED_DOC_EXTENSIONS"] = [
    ".xls",
    ".xlsx",
    ".pdf",
    ".doc",
    ".docx",
]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/images/<email>")
def index_images(email):

    images = []

    os.makedirs(email + "/" + app.config["IMAGES_DIRECTORY"], exist_ok=True)
    files = os.listdir(email + "/" + app.config["IMAGES_DIRECTORY"])

    for file in files:
        if os.path.splitext(file)[1].lower() in app.config["ALLOWED_IMAGE_EXTENSIONS"]:
            images.append(file)

    return render_template("image_upload.html", images=images, email=email)


@app.route("/docs/<email>")
def index_docs(email):
    os.makedirs(email + "/" + app.config["DOCUMENTS_DIRECTORY"], exist_ok=True)
    files = os.listdir(email + "/" + app.config["DOCUMENTS_DIRECTORY"])
    docs = []

    for file in files:
        if os.path.splitext(file)[1].lower() in app.config["ALLOWED_DOC_EXTENSIONS"]:
            docs.append(file)

    return render_template("docs_upload.html", docs=docs, email=email)


@app.route("/upload/<email>", methods=["POST"])
def upload(email):
    try:

        file = request.files["file"]

        if file:
            extension = os.path.splitext(file.filename)[1].lower()

            if extension not in app.config["ALLOWED_IMAGE_EXTENSIONS"]:
                return "File is not allowed."

            file.save(
                os.path.join(
                    email + "/" + app.config["IMAGES_DIRECTORY"],
                    secure_filename(file.filename),
                )
            )

    except RequestEntityTooLarge:
        return "File is larger than the 16MB limit."

    return redirect("/images/" + email)


@app.route("/docsUpload/<email>", methods=["POST"])
def upload_docs(email):
    try:
        file = request.files["file"]

        if file:
            extension = os.path.splitext(file.filename)[1].lower()

            if extension not in app.config["ALLOWED_DOC_EXTENSIONS"]:
                return "File is not allowed."

            file.save(
                os.path.join(
                    email + "/" + app.config["DOCUMENTS_DIRECTORY"],
                    secure_filename(file.filename),
                )
            )

    except RequestEntityTooLarge:
        return "File is larger than the 16MB limit."

    return redirect("/docs/" + email)


@app.route("/serve-image/<filename>/<email>", methods=["GET"])
def serve_image(filename, email):
    return send_from_directory(email + "/" + app.config["IMAGES_DIRECTORY"], filename)


@app.route("/serve-doc/<filename>/<email>", methods=["GET"])
def serve_image_docs(filename, email):
    return send_from_directory(
        email + "/" + app.config["DOCUMENTS_DIRECTORY"], filename
    )
