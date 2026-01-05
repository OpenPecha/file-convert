from dataclasses import field
import mimetypes
import os.path
import io
import requests

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload
from googleapiclient.http import MediaIoBaseDownload

SCOPES = ["https://www.googleapis.com/auth/drive"]

def main():
    "shows basic usage of the Drive v3 API"

    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    try:
        service = build("drive", "v3", credentials=creds)

        file_metadata = {"name":"converted_doc",
        "mimeType":"application/vnd.google-apps.document"}
        file_path = "samples/sample4.docx"
        file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
        if file_size_mb <10:

            media = MediaFileUpload(file_path, mimetype="application/msword",resumable=True)
        
            file = (
                service.files()
                .create(body = file_metadata, media_body = media, fields ="id")
                .execute()
            )
            print(f"File ID: {file.get('id')}")
            file_id = file.get('id')
            request = service.files().export_media(
                fileId = file_id, mimeType ="application/rtf"
            )
            file = io.BytesIO()
            downloader = MediaIoBaseDownload(file, request)
            done = False
            while done is False:
                status, done = downloader.next_chunk()
                print(f"Download {int(status.progress() * 100)}%.")
            with open("output.rtf", "wb") as f:
                f.write(file.getvalue())
            print("Conversion complete!")
        else:
            media = MediaFileUpload(file_path, mimetype="application/msword")
        
            file = (
                service.files()
                .create(body = file_metadata, media_body = media, fields ="id")
                .execute()
            )
            print(f"File ID: {file.get('id')}")
            file_id = file.get('id')
            file_info = service.files().get(
                fileId=file_id, fields="exportLinks"
            ).execute()
            export_links = file_info.get("exportLinks", {})
            rtf_url = export_links.get("application/rtf")
            if not rtf_url:
                raise ValueError("RTF export link unavailable")
            header = {"Authorization":f"Bearer {creds.token}"}
            output_path = "output.rtf"
            
            with requests.get(rtf_url, headers=header, stream=True) as response:
                response.raise_for_status()
                with open(output_path, "wb") as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                print(f"Conversion complete! Saved to {output_path}")
    except HttpError as error:
        print(f"An error occurred: {error}")
        creds = None


if __name__ == "__main__":
    main()