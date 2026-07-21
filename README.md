## About Ricky Roads AI
Ricky is an AI assistant specialized on mathematics. He can help with understanding math concepts and solving problems.

## Used model
Ricky is based on the gpt-5-mini model with qwen3-8b as the backup model.

## Tools
Tools he can use:
- lucky number = calculates a lucky number based on a the birthdate you give
- matrix calculator = can do multiple matrix operations
- equation solver = used to calculate linear and quadratic functions
- shape drawer = draws a 2D shape

## Preparation
Create a virtual environment using the command `python -m venv [venv name]`. <br>
Use the `pip install -r requirements.txt` in the terminal before running the script.

## How to run
You need to get the API using your Libra account to connect to Azure. Then change the `API_KEY` in `config.py` to ="[api key here]". <br>
Run the web UI with streamlit by navigating to the folder where the `web_ui.py` file is and use command `streamlit run web_ui.py`. <br>
Using the terminal, navigate to the folder where the `main.py` file is and write command `python main.py`.<br>
### OR <br>
Run `main.py` in an IDE.

## Use cases
- "I am ninenth grade, what is a matrix?"
- "I am in primary school, how do I multiply numbers?"
- "I am 20 years old. Explain calculus concepts that I should know by this age."