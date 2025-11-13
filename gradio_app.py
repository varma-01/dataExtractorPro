import gradio as gr
from main import run_main_with_file
import mydb
import json

cursor, conn = mydb.create_connection()
dropdown_choices = mydb.query_all_emp_names(cursor)
mydb.close_connection(conn)

PLACEHOLDER_TEXT = 'Select employee to match'
full_choices_list = [PLACEHOLDER_TEXT] + [name[0] for name in dropdown_choices]


# Define a simple processing function
def process_text(file_name):

    json_str_output = run_main_with_file(file_name)
    return json_str_output


def compare_dicts_and_sort(dict1, dict2):
    """
    Compares two dictionaries, sorts key-value pairs into matches and discrepancies.

    Handles list fields by converting them to JSON strings *before* comparison 
    to ensure lists with identical elements but perhaps different ordering or 
    different object types are handled consistently if saved to a DB.

    Args:
        dict1 (dict): The first dictionary (e.g., source data).
        dict2 (dict): The second dictionary (e.g., database retrieved data).

    Returns:
        dict: A dictionary containing 'matches' (dict), 'discrepancies' (dict),
              and 'missing_in_dict2' (list of keys missing from the second dict).
    """

    matches = {}
    discrepancies = {}
    missing_in_dict2 = []

    # Helper function to prepare values for consistent comparison/storage
    def prepare_value(value):
        if isinstance(value, list):
            # Convert list to a JSON string for consistent representation
            return json.dumps(value, sort_keys=True) 
        elif isinstance(value, bool):
            # Ensure boolean comparison is consistent if one side uses True/False and the other 'true'/'false' or 1/0
            return int(value) 
        else:
            return value

    # Iterate through the keys of the first dictionary
    for key, val1 in dict1.items():
        val1_prepared = prepare_value(val1)

        if key in dict2:
            val2 = dict2[key]
            val2_prepared = prepare_value(val2)

            if val1_prepared == val2_prepared:
                matches[key] = val1_prepared
            else:
                discrepancies[key] = {
                    'form_value': val1_prepared,
                    'db_value': val2_prepared
                }
        else:
            missing_in_dict2.append(key)

    # Note: Keys unique to dict2 are not explicitly handled here, 
    # as typically dict1 is the reference source data being validated against dict2 (the DB record).

    return (json.dumps(matches, indent=2), json.dumps(discrepancies, indent=2), json.dumps(missing_in_dict2, indent=2))


def handle_submit(file_name, selected_name):
    if selected_name == PLACEHOLDER_TEXT:
        return "Please select a valid employee name from the dropdown."

    result = process_text(file_name)

    cursor, conn = mydb.create_connection()
    data_from_db = mydb.query_emp_data(cursor, selected_name)

    if not data_from_db:
        return f"No data found in the database for employee: {selected_name}", {}, {}
    
    data_from_db = data_from_db  # Assuming we take the first matching record
    matches, discrepancies, missing_in_dict2 = compare_dicts_and_sort(json.loads(result), data_from_db)

    mydb.close_connection(conn)
    return result, matches, discrepancies


# Create the Gradio interface
with gr.Blocks() as demo:
    gr.Markdown("Document Processor and Validator")
    
    with gr.Row():
        dropdown_input = gr.Dropdown(
            label="Select Person to Match with", 
            choices=full_choices_list,
            value=PLACEHOLDER_TEXT,  # Set the default value here
            interactive=True
        )

        text_input = gr.Textbox(label="Enter file name with extension", placeholder="File name...")
    
    submit_button = gr.Button("Submit and Validate")
    
    with gr.Row():
        output_box = gr.Textbox(label="Output", lines= 20, interactive=False)
        matches_box = gr.Textbox(label="Matches", lines= 20, interactive=False)
        discrepancies_box = gr.Textbox(label="Discrepancies", lines= 20, interactive=False)
    
    # Link the button click to the function
    submit_button.click(
        fn=handle_submit, 
        inputs=[text_input, dropdown_input],
        outputs=[output_box, matches_box, discrepancies_box]
    )


# Launch the app
if __name__ == "__main__":
    demo.launch()
