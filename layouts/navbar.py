import dash_mantine_components as dmc
from dash import Output, Input,State, clientside_callback
from dash_iconify import DashIconify
from utils import get_icon


def create_navbar(data):
    if data['tipo_empresa'] == "COMERCIAL" or data['tipo_empresa'] == "Comercial":
        return \
        dmc.AppShellNavbar(
            id="navbar",
            children=[
                dmc.NavLink(
                            label="Home",
                            id = "navlink-home",
                            active="exact",
                            href="/",
                            leftSection=get_icon(icon="tabler:home"),
                        ),
                dmc.NavLink(
                    label="Costos",
                    leftSection=get_icon(icon="tabler:shield-dollar"),
                    childrenOffset=28,
                    children=[
                        dmc.NavLink(
                            label="Pruebas",
                            id = "navlink-dashboard",
                            active="exact",
                            href="/costos-diarios"
                        ),
                        dmc.NavLink(
                            label="Comparativo",
                            id = "navlink-dashboard",
                            active="exact",
                            href="/costos-comparativo"
                        ),
                        dmc.NavLink(
                            label="Proyeccion",
                            id = "navlink-dashboard",
                            active="exact",
                            href="/costos-fore"
                        ),
                        #dmc.NavLink(label="Second child link"),
                        #dmc.NavLink(
                        #    label="Nested parent link",
                        #    childrenOffset=28,
                        #    children=[
                        #        dmc.NavLink(label="First child link"),
                        #        dmc.NavLink(label="Second child link"),
                        #        dmc.NavLink(label="Third child link"),
                        #    ],
                        #),
                    ],
                ),
                dmc.NavLink(
                    label="Produccion",
                    leftSection=get_icon(icon="tabler:timeline-event"),
                    childrenOffset=28,
                    opened=False,
                    children=[
                        dmc.NavLink(
                            leftSection=get_icon(icon="tabler:barcode"),
                            label="Producto Terminado",
                            id = "navlink-dashboard",
                            active="exact",
                            href="/producto-terminado"
                        ),
                    ],
                ),
                
            ],
            p=0,
        )
    else:
        return \
        dmc.AppShellNavbar(
            id="navbar",
            children=[
                dmc.NavLink(
                    label="Never",
                    leftSection=get_icon(icon="tabler:gauge"),
                    childrenOffset=28,
                    children=[
                        dmc.NavLink(label="First child link"),
                        dmc.NavLink(label="Second child link"),
                        dmc.NavLink(
                            label="Nested parent link",
                            childrenOffset=28,
                            children=[
                                dmc.NavLink(label="First child link"),
                                dmc.NavLink(label="Second child link"),
                                dmc.NavLink(label="Third child link"),
                            ],
                        ),
                    ],
                ),
                
                
            ],
            p=0,
        )