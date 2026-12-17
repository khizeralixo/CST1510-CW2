# The Game Vault

This is a streamlit web application that I created for exploring, visualising, managing and asking an AI assistant about any and all global sales data.

Built for **CST1510 Coursework 2**

**Dataset**: Video Game Sales ('DATA/vgsales.csv', sourced from Kaggle / VGChartz).

## Features

- User registration and login with 'bcrypt' password hashing.
- Protected multi-page Streamlit interface using 'st.session_state'
- Interactive search, range filtering, and sorting ('Game Library')
- Regional and genre sales analytics ('Game Sales Dashboard')
- Add, update, and delete game records in SQLite ('Manage Games')
- AI Q&A assistant powered by Groq ('Game Assistant')

## How to Install and Run

1. Install dependencies:

```bash
         python -m pip install -r requirements.txt
```

2. Load the CSV into the SQLite database:

```bash
         python load_data.py 
```

3. Start the streamlit app:

```bash
        streamlit run main.py
```

4. Copy .streamlit/secrets.toml.example to .streamlit/secrets.toml and paste your own Groq or OpenAI key inside.

## How to run tests

Run the automated pytest suite from the folder that the project is located in:

```bash
        python -m pytest
```

## Project Structure


1. **main.py**                      Home page with login, 
                                    registration,  and logout.

2. **load_data.py**                 Loads and cleans DATA/vgsales.
                                    csv into SQLite

3. **pages/1_Game_Library.py**      Search, filter by Global Sales,
                                    and sort games.

4. **pages/2_Game_Sales_Dashboard.py** Metrics, year/genre filters, and regional sales charts

5. **pages/3_Manage_Games.py**          Create, update, and delete
                                        videogame records.
                                         

6. **pages/4_Game_Assistant.py**    Chat interface for asking the 
                                    AI about the dataset

7. **app_model/db.py**              Connects to DATA/app.db.

8. **app_model/schema.py**          Creates the users table.

9. **app_model/users.py**           Registration, login, and bcrypt
                                    password verification.

10. **app_model/records.py**         Data cleaning and SQLite.

11. **app_model/game.py**           Game and GameStats classes.

12. **app_model/session.py**        st.session_state and 
                                    page protection.

13. **app_model/ai.py**             Summarises the dataset and 
                                    queries the AI API.

14. **tests/test_project.py**       10 automated pytest tests.

15. **DATA/vgsales.csv**            Raw video game sales dataset.

16. **requirements.txt**            Python package dependencies.

17. **.gitignore**                  Excludes secrets, virtual 
                                    environment, and local database files.
