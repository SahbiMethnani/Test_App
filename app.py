# app.py
import dash
import dash_bootstrap_components as dbc
from database import init_database
from layout import create_main_layout
from callbacks import register_callbacks


init_database()

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Gestion des Tickets"

app.layout = create_main_layout()

register_callbacks(app)


if __name__ == '__main__':
    app.run(debug=True)