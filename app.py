import streamlit as st
import google.generativeai as genai
import os
import re
from dotenv import load_dotenv
import sqlite3
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)
if not api_key:
    st.error("Missing API key. Add GOOGLE_API_KEY or GEMINI_API_KEY to your .env file.")
    st.stop()

#Function to load Google Gemini  model
def get_gemini_response(prompt):
    model = "gemini-2.5-flash"
    response = genai.GenerativeModel(model).generate_content(prompt)
    return response.text


def extract_sql_query(raw_response):
    text = (raw_response or "").strip()

    # Prefer fenced SQL block content when present.
    code_blocks = re.findall(r"```(?:sql)?\s*(.*?)```", text, flags=re.IGNORECASE | re.DOTALL)
    if code_blocks:
        text = code_blocks[0].strip()

    # Remove common prefixes like "SQL", "SQL Query:", "Query -".
    text = re.sub(r"^\s*(sql\s*query|sql|query)\s*[:\-]\s*", "", text, flags=re.IGNORECASE)

    # Extract the first SQL statement starting from a known SQL keyword.
    keyword_match = re.search(
        r"\b(select|with|insert|update|delete)\b[\s\S]*",
        text,
        flags=re.IGNORECASE,
    )
    if keyword_match:
        text = keyword_match.group(0).strip()

    # Keep only the first statement if model returns extra explanation.
    if ";" in text:
        text = text.split(";", 1)[0].strip()

    return text.rstrip(";") + ";"

##function to execute SQL query and return results
def execute_sql_query(query):
    query = extract_sql_query(query)
    conn=sqlite3.connect('student.db')
    cursor=conn.cursor()
    try:
        cursor.execute(query)
        results=cursor.fetchall()
        conn.commit()
        return results
    except Exception as e:
        return str(e)
    finally:
        conn.close()

##Define Prompt template
def create_prompt(user_input):
    prompt=f"""
    You are an assistant that converts natural language to SQL queries. 
    The database has a table named 'students' with the following columns: 
    id, name, age, grade, section, mark.
    \nExample -Tell me all the students studying in Section A and have a grade of A.
    SQL Query - SELECT * FROM students WHERE section='Section A' AND grade='A';
    
    User Query: {user_input}
    
    Please provide only the SQL query to retrieve the requested information.
    Do not include labels like "SQL Query:" and do not add explanations.
    """
    return prompt

##Streamlit App
st.title("Natural Language to SQL Query Generator")
user_input=st.text_input("Enter your query about the students database:")

if "sql_query" not in st.session_state:
    st.session_state.sql_query = ""

if st.button("Generate SQL Query"):
    prompt=create_prompt(user_input)
    sql_query=extract_sql_query(get_gemini_response(prompt))
    st.session_state.sql_query = sql_query

if st.session_state.sql_query:
    st.subheader("Generated SQL Query:")
    st.code(st.session_state.sql_query, language='sql')

    if st.button("Execute SQL Query"):
        results=execute_sql_query(st.session_state.sql_query)
        st.subheader("Query Results:")
        if isinstance(results, str):
            st.error(f"Error executing query: {results}")
        elif results:
            for row in results:
                st.write(row)
        else:
            st.info("No results found.")

