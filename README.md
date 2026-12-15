To install this project, use the following steps:
1. Make sure Python 3.9+, Python package installer, and SQLite
   
2. Download the GitHub repository
   
3. Extract the ZIP file for the repository
   
4. In your terminal run the following command to get the libraries needed
   pip install streamlit pandas
   
5. With both 1. smarthomehub_app.py and 2. smarthomehub.sql run the following command in the terminal to create the database
   sqlite3 smarthomehub.db < smarthomehub.sql
   
6. To run the Streamlit application, run the following command in the terminal:
   streamlit run smarthomehub_app.py
   The command should open a URL: http://localhost:8501
