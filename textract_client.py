import boto3, time
from typing import List, Dict

def textract_extract_pages_async(bucket: str, key: str) -> List[Dict]:
    """Async Textract OCR: start -> poll -> gather paginated results."""
    textract = boto3.client("textract")
    start = textract.start_document_text_detection(
        DocumentLocation={"S3Object": {"Bucket": bucket, "Name": key}}
    )
    job_id = start["JobId"]

    while True:
        print(f"Polling Textract job {job_id} status…")
        result = textract.get_document_text_detection(JobId=job_id)
        if result["JobStatus"] == "SUCCEEDED":
            break
        elif result["JobStatus"] == "FAILED":
            raise RuntimeError(f"Textract job {job_id} failed.")
        time.sleep(5)

    pages, next_token = [], None
    while True:
        resp = textract.get_document_text_detection(JobId=job_id, NextToken=next_token) if next_token else result
        pages.append(resp)
        next_token = resp.get("NextToken")
        if not next_token:
            break
    return pages


def extract_line_blocks(page_json: Dict) -> List[Dict]:
    """Pull LINE blocks and convert bboxes."""
    lines = []
    for b in page_json.get("Blocks", []):
        if b.get("BlockType") == "LINE" and "Text" in b:
            box = b["Geometry"]["BoundingBox"]
            lines.append({
                "text": b["Text"],
                "bbox": [
                    int(box["Left"]*1000),
                    int(box["Top"]*1000),
                    int((box["Left"]+box["Width"])*1000),
                    int((box["Top"]+box["Height"])*1000)
                ],
                "page": b.get("Page", 1)
            })
    return lines
