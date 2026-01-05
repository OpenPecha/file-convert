# file-convert ཡིག་ཆ་བཅོས་འགྱུར།
# Docx to rtf using google drive api

# Overview
This guide provid a simple way to convert docx or doc to rtf format using google drive api for files under 10mb and more than 10mb.
We are using google drive api here.

## Files under 10 mb
we upload the file to google drive in google doc format and then download the exported file into our own rtf format using the .export() function where exported file size is less than 10mb.

## Files avove 10 mb
When the file is too large to direct download (MediaIoBaseDownload), we upload the file into google doc and download the file using its media url via http.


