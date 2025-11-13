import os
import json
from typing import List, Dict, Tuple
# from PIL import Image
from textract_client import textract_extract_pages_async, extract_line_blocks
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_aws import ChatBedrock

def process_document_from_s3(bucket: str, key: str) -> List[Dict]:
    print("Starting async Textract OCR…")
    pages = textract_extract_pages_async(bucket, key)
    lines = [l for p in pages for l in extract_line_blocks(p)]
    if not lines:
        return {}

    print(f"Loaded {len(lines)} text lines ")
    return lines


def get_text_from_lines(lines: List[Dict]) -> str:
    """
    Concatenate text from line dicts into a single string.
    """
    texts = [line["text"].strip() for line in lines if line["text"].strip()]
    return "\n".join(texts)


def get_key_values(text: str) -> dict:
    """
    Normalize and validate key–value pairs using an LLM.
    Converts to JSON, merges duplicates, standardizes dates, etc.
    """
    llm = ChatBedrock(model_id="anthropic.claude-3-sonnet-20240229-v1:0", temperature=0.0)

    prompt = PromptTemplate.from_template(
        """
        You are a precise information extraction assistant.
        Extract values for the following fields from the given text and output valid minified JSON only:

        employee_name,  
        employer_name,  
        date_certification_requested DATE,  
        date_certification_due DATE,  
        employee_job_title,  
        job_description_attached BOOLEAN,  
        employee_regular_work_schedule TEXT,  
        employee_essential_job_function TEXT,  
        health_care_provider_name,  
        health_care_provider_address TEXT,  
        health_care_provider_type,  
        health_care_provider_phone,  
        health_care_provider_fax,  
        health_care_provider_email,  
        condition_start_date DATE,  
        condition_duration,  
        has_inpatient_care BOOLEAN,  
        inpatient_care_dates TEXT (comma-delimited),  
        has_incapacity_plus_treatment BOOLEAN,  
        incapacity_start_date DATE,  
        incapacity_end_date DATE,  
        incapacity_treatment_dates TEXT (comma-delimited),  
        has_continuing_treatment BOOLEAN,  
        has_pregnancy BOOLEAN,  
        expected_delivery_date DATE,  
        has_chronic_condition BOOLEAN,  
        has_permanent_or_long_term_condition BOOLEAN,  
        has_conditions_requiring_multiple_treatments BOOLEAN,  
        treatment_details TEXT,  
        planned_treatment_dates TEXT (comma-delimited),  
        referral_nature_of_treatment TEXT,  
        referral_start_date DATE,  
        referral_end_date DATE,  
        referral_duration,  
        reduced_schedule_start_date DATE,  
        reduced_schedule_end_date DATE,  
        reduced_schedule_details TEXT,  
        incapacity_continuous_start_date DATE,  
        incapacity_continuous_end_date DATE,  
        intermittent_frequency_times,  
        intermittent_duration_value,  
        unable_to_perform_job_functions (description),  
        healthcare_provider_signature_date DATE  

        Understand the document, detect and map values, normalize datatypes,
        preserve comma-delimited lists (no spaces), include units like hours, times per week for durations/frequencies, 
        interpret checkboxes (1/checked=true, 0/unchecked=false),
        infer logical structure, and output only valid JSON with:
        lower_snake_case keys
        MM/DD/YYYY date format
        (XXX) XXX-XXXX phone format
        empty strings for missing values
        Do not include markdown, text, or explanations before or after the JSON.
        Text:{text}
        """
    )

    # modern LangChain “runnable” chain
    chain = prompt | llm | JsonOutputParser()

    resp = chain.invoke({"text": text})

    print("Extraction and normalization complete.")

    return resp

def run_main_with_file(filename: str) -> str:
    bucket = "data-extractor-1"
    key = "input/" + filename
    lines = process_document_from_s3(bucket, key)
    text = get_text_from_lines(lines)
    kv_pairs = get_key_values(text)
    return json.dumps(kv_pairs, indent=2)

