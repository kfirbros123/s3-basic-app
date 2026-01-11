import boto3
from botocore.exceptions import ClientError
from flask import Flask, Response, send_file, abort
import tempfile
import os
import html

# ==============================
# AWS CREDENTIALS (EDIT THESE)
# ==============================
AWS_ACCESS_KEY_ID = "ACCESS_KEY"
AWS_SECRET_ACCESS_KEY = "SECRET_KEY"
AWS_REGION = "us-east-1"
BUCKET_NAME = "assaf-s3-demo-bucket"

# ==============================
# S3 CLIENT
# ==============================
s3 = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_REGION,
)

# ==============================
# FLASK APP
# ==============================
app = Flask(__name__)


@app.route("/health")
def health():
    return Response("OK", status=200)


@app.route("/")
def index():
    return Response("Hello from Kfir", status=200)


@app.route("/assets/")
def list_assets():
    """
    UI that lists all objects in the bucket
    """
    try:
        response = s3.list_objects_v2(Bucket=BUCKET_NAME)
        objects = response.get("Contents", [])

        html_rows = []
        for obj in objects:
            key = obj["Key"]
            safe_key = html.escape(key)
            html_rows.append(
                f'<li><a href="/assets/{safe_key}">{safe_key}</a></li>'
            )

        page = f"""
        <html>
            <head>
                <title>S3 Assets</title>
            </head>
            <body>
                <h1>Bucket: {BUCKET_NAME}</h1>
                <ul>
                    {''.join(html_rows) if html_rows else '<li>No files found</li>'}
                </ul>
            </body>
        </html>
        """

        return Response(page, status=200, mimetype="text/html")

    except ClientError as e:
        abort(500, str(e))


@app.route("/assets/<path:s3_key>")
def get_asset(s3_key):
    """
    Download a file from S3 and return it
    """
    try:
        tmp_file = tempfile.NamedTemporaryFile(delete=False)
        s3.download_file(BUCKET_NAME, s3_key, tmp_file.name)

        return send_file(
            tmp_file.name,
            as_attachment=True,
            download_name=os.path.basename(s3_key)
        )

    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        if error_code == "NoSuchKey":
            abort(404, "File not found")
        abort(500, str(e))


# ==============================
# MAIN
# ==============================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)

export AWS_ACCESS_KEY_ID=ASIAX2O62TYBCFQHOYHP
export AWS_SECRET_ACCESS_KEY=CNex+6mR4ExeG95A/HzyyhY88vF30yKOn1V9qYw4
export AWS_DEFAULT_REGION=eu-west-1
