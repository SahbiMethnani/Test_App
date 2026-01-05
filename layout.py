# layout.py
from dash import dcc, html
import dash_bootstrap_components as dbc


def create_ticket_form():
    return dbc.Card([
        dbc.CardHeader(html.H4("Créer un Nouveau Ticket")),
        dbc.CardBody([
            dbc.Label("Titre du Ticket *"),
            dbc.Input(id="titre", placeholder="Entrez le titre", className="mb-3"),

            dbc.Label("Type de Ticket *"),
            dcc.Dropdown(
                id="type-ticket",
                options=[
                    {"label": "Parent", "value": "parent"},
                    {"label": "Child", "value": "child"}
                ],
                placeholder="Sélectionnez le type",
                className="mb-3"
            ),

            html.Div(id="parent-selector", children=[
                dbc.Label("Ticket Parent"),
                dcc.Dropdown(id="parent-id", className="mb-3")
            ], style={"display": "none"}),

            dbc.Label("Créateur du Ticket *"),
            dcc.Dropdown(id="createur", className="mb-3", placeholder="Sélectionnez le créateur"),

            dbc.Label("Développeur Assigné"),
            dcc.Dropdown(id="developpeur", className="mb-3", placeholder="Sélectionnez un développeur"),

            dbc.Label("Description"),
            dbc.Textarea(id="description", placeholder="Description détaillée", className="mb-3", rows=3),

            dbc.Label("Type de Développement"),
            dcc.Dropdown(
                id="type-dev",
                options=[
                    {"label": "Backend", "value": "backend"},
                    {"label": "Frontend", "value": "frontend"}
                ],
                placeholder="Backend ou Frontend",
                className="mb-3"
            ),

            html.Div(id="backend-fields", children=[
                dbc.Label("Request/Response"),
                dbc.Textarea(id="request-response", placeholder="Détails de la requête/réponse", 
                            className="mb-3", rows=2)
            ], style={"display": "none"}),

            html.Div(id="frontend-fields", children=[
                dbc.Label("Composant Concerné"),
                dbc.Input(id="composant", placeholder="Nom du composant", className="mb-3")
            ], style={"display": "none"}),

            dbc.Label("Analyse du Ticket"),
            dbc.Textarea(id="analyse", placeholder="Analyse technique", className="mb-3", rows=3),

            dbc.Label("Degré d'Importance *"),
            dcc.Dropdown(
                id="urgence",
                options=[
                    {"label": "🔴 Urgent", "value": "urgent"},
                    {"label": "🟡 Normal", "value": "normal"},
                    {"label": "🟢 Faible", "value": "faible"}
                ],
                placeholder="Sélectionnez l'urgence",
                className="mb-3"
            ),

            dbc.Button("Créer le Ticket", id="submit-btn", color="primary", className="w-100")
        ])
    ], className="mb-4")


def create_tickets_list_section():
    return dbc.Card([
        dbc.CardHeader([
            dbc.Row([
                dbc.Col(html.H4("Liste des Tickets"), width=6),
                dbc.Col([
                    dbc.Input(id="search-input", placeholder="🔍 Rechercher un ticket...", 
                              type="text", className="mb-2")
                ], width=6)
            ])
        ]),
        dbc.CardBody([
            html.Div(id="tickets-table")
        ])
    ])


def create_user_form():
    return dbc.Card([
        dbc.CardHeader(html.H4("Ajouter un Utilisateur")),
        dbc.CardBody([
            dbc.Label("Nom *"),
            dbc.Input(id="user-nom", placeholder="Nom de l'utilisateur", className="mb-3"),
            
            dbc.Label("Email"),
            dbc.Input(id="user-email", placeholder="email@example.com", type="email", className="mb-3"),
            
            dbc.Label("Rôle"),
            dcc.Dropdown(
                id="user-role",
                options=[
                    {"label": "Admin", "value": "Admin"},
                    {"label": "Développeur", "value": "Développeur"},
                    {"label": "Testeur", "value": "Testeur"},
                    {"label": "Manager", "value": "Manager"}
                ],
                placeholder="Sélectionnez un rôle",
                className="mb-3"
            ),
            
            dbc.Button("Ajouter l'Utilisateur", id="add-user-btn", color="success", className="w-100")
        ])
    ])


def create_users_list_section():
    return dbc.Card([
        dbc.CardHeader(html.H4("Liste des Utilisateurs")),
        dbc.CardBody([
            html.Div(id="users-table")
        ])
    ])


def create_main_layout():
    return dbc.Container([
        dcc.Store(id='refresh-trigger', data=0),
        dcc.Store(id='delete-user-id', data=None),

        dbc.Row([
            dbc.Col(html.H1("🎫 Plateforme de Gestion des Tickets de Test", 
                            className="text-center text-primary mb-4"), width=12)
        ]),

        dbc.Tabs([
            dbc.Tab(label="📋 Tickets", children=[
                dbc.Row([
                    dbc.Col(create_ticket_form(), width=4),
                    dbc.Col(create_tickets_list_section(), width=8)
                ], className="mt-3")
            ]),

            dbc.Tab(label="👥 Utilisateurs", children=[
                dbc.Row([
                    dbc.Col(create_user_form(), width=4),
                    dbc.Col(create_users_list_section(), width=8)
                ], className="mt-3")
            ])
        ]),

        dbc.Modal([
            dbc.ModalHeader(dbc.ModalTitle("Notification")),
            dbc.ModalBody(id="modal-body"),
            dbc.ModalFooter(
                dbc.Button("Fermer", id="close-modal", className="ms-auto")
            ),
        ], id="modal", is_open=False),

        dbc.Modal([
            dbc.ModalHeader(dbc.ModalTitle("Confirmation")),
            dbc.ModalBody(id="confirm-modal-body"),
            dbc.ModalFooter([
                dbc.Button("Annuler", id="cancel-delete", color="secondary", className="me-2"),
                dbc.Button("Confirmer", id="confirm-delete", color="danger")
            ]),
        ], id="confirm-modal", is_open=False),

    ], fluid=True, className="p-4")