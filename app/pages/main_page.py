"""
Module implementing the main page

NB: try to keep your pages as small as this one, isolating components/plots in dedicated modules.
"""
import dash_mantine_components as dmc
import plotly.graph_objects as go 
from dash import callback
from dash import dcc
from dash import html
from dash import Input
from dash import Output
from dash import register_page
from ecodev_core import logger_get
from ecodev_front import URL

from app.components.intro import INTRO_SECTION


log = logger_get(__name__)
register_page(__name__, path='/')

PAGE_ID = 'main-page'
layout = [
    html.Div(id=PAGE_ID,
        children= [
            html.H4("Interactive color selection with simple Dash example"),
            html.P("Select color:"),
            dcc.Dropdown(
                id="dropdown1",
                options=["Gold", "MediumTurquoise", "Pink"],
                value="Pink",
                clearable=False,
            ),
            dcc.Dropdown(
                id="dropdown2",
                options=["a,b,c","d,e,f"],
                value="a,b,c",
                clearable=False,
            ),
            dcc.Graph(id="graph",figure = go.Figure(go.Bar(x=["a", "b", "c"], y=[2, 3, 1], marker_color="pink"))),
        ])]


@callback(Output("graph", "figure"), Input("dropdown1", "value"), Input("dropdown2", "value"))
def display_color(color, values):
    if values == "a,b,c": 
        figure = go.Figure(go.Bar(x=["a", "b", "c"], y=[2, 3, 1], marker_color=color))
    else: 
        figure = go.Figure(go.Bar(x=["d", "e", "f"], y=[5, 6, 4], marker_color=color))
    return figure


#           Input(URL, 'pathname'))
# def get_main_page(pathname):
#     """
#     Renders main page.
#     Note - This page is visible without user login.
#     """
#     return dmc.Container(INTRO_SECTION, size='md')
