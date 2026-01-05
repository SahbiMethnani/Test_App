from dash import Input, Output, State, ALL, ctx, html, no_update
import dash_bootstrap_components as dbc
from database import get_db_connection, get_users_dropdown_options, get_parent_tickets_dropdown_options
from utils import load_tickets_table
import sqlite3

import pandas as pd             

def register_callbacks(app):

    @app.callback(
        [Output("createur", "options"),
         Output("developpeur", "options"),
         Output("parent-id", "options")],
        Input("refresh-trigger", "data")
    )
    def update_dropdowns(_):
        users = get_users_dropdown_options()
        parents = get_parent_tickets_dropdown_options()
        return users, users, parents


    @app.callback(
        Output("parent-selector", "style"),
        Input("type-ticket", "value")
    )
    def toggle_parent_selector(type_ticket):
        return {"display": "block"} if type_ticket == "child" else {"display": "none"}


    @app.callback(
        [Output("backend-fields", "style"),
         Output("frontend-fields", "style")],
        Input("type-dev", "value")
    )
    def toggle_dev_fields(type_dev):
        if type_dev == "backend":
            return {"display": "block"}, {"display": "none"}
        elif type_dev == "frontend":
            return {"display": "none"}, {"display": "block"}
        return {"display": "none"}, {"display": "none"}


    @app.callback(
        Output("tickets-table", "children"),
        [Input("refresh-trigger", "data"),
         Input("search-input", "value"),
         Input({'type': 'toggle-status', 'index': ALL}, 'n_clicks')]
    )
    def update_tickets_table(refresh, search_value, toggle_clicks):
        triggered_id = ctx.triggered_id
        if isinstance(triggered_id, dict) and triggered_id.get('type') == 'toggle-status':
            ticket_id = triggered_id['index']
            with get_db_connection() as conn:
                c = conn.cursor()
                c.execute("SELECT statut FROM tickets WHERE id = ?", (ticket_id,))
                current = c.fetchone()[0]
                new_status = "Fermé" if current == "Ouvert" else "Ouvert"
                c.execute("""
                    UPDATE tickets 
                    SET statut = ?, date_modification = CURRENT_TIMESTAMP 
                    WHERE id = ?
                """, (new_status, ticket_id))
                conn.commit()

        return load_tickets_table(search_value)


    @app.callback(
        Output("users-table", "children"),
        [Input("refresh-trigger", "data"),
         Input({'type': 'delete-user', 'index': ALL}, 'n_clicks')]
    )
    def update_users_table(refresh, delete_clicks):
        with get_db_connection() as conn:
            df = pd.read_sql_query("SELECT id, nom, email, role, date_creation FROM users ORDER BY nom", conn)

        if df.empty:
            return html.P("Aucun utilisateur", className="text-center text-muted")

        rows = []
        for _, row in df.iterrows():
            rows.append(html.Tr([
                html.Td(f"#{row['id']}"),
                html.Td(row['nom']),
                html.Td(row['email'] or '-'),
                html.Td(dbc.Badge(row['role'], color="primary")),
                html.Td(row['date_creation'][:16] if row['date_creation'] else ''),
                html.Td(
                    dbc.Button("Supprimer", 
                               id={'type': 'delete-user', 'index': row['id']},
                               color="danger", size="sm")
                )
            ]))

        return dbc.Table([
            html.Thead(html.Tr([
                html.Th("ID"), html.Th("Nom"), html.Th("Email"),
                html.Th("Rôle"), html.Th("Date Création"), html.Th("Action")
            ])),
            html.Tbody(rows)
        ], bordered=True, hover=True, responsive=True, striped=True)


    @app.callback(
        [Output("modal", "is_open"),
         Output("modal-body", "children"),
         Output("refresh-trigger", "data", allow_duplicate=True),
         Output("confirm-modal", "is_open", allow_duplicate=True),
         Output("confirm-modal-body", "children"),
         Output("delete-user-id", "data")],
        [Input("submit-btn", "n_clicks"),
         Input("add-user-btn", "n_clicks"),
         Input("close-modal", "n_clicks"),
         Input({'type': 'delete-user', 'index': ALL}, 'n_clicks'),
         Input("confirm-delete", "n_clicks"),
         Input("cancel-delete", "n_clicks")],
        [State("titre", "value"),
         State("type-ticket", "value"),
         State("parent-id", "value"),
         State("developpeur", "value"),
         State("createur", "value"),
         State("description", "value"),
         State("type-dev", "value"),
         State("request-response", "value"),
         State("composant", "value"),
         State("analyse", "value"),
         State("urgence", "value"),
         State("user-nom", "value"),
         State("user-email", "value"),
         State("user-role", "value"),
         State("modal", "is_open"),
         State("confirm-modal", "is_open"),
         State("delete-user-id", "data"),
         State("refresh-trigger", "data")],
        prevent_initial_call=True
    )
    def global_actions_handler(*args):
        # Déballage des arguments
        submit_n, adduser_n, close_n, delete_ns, confirm_n, cancel_n = args[:6]
        titre, type_ticket, parent_id, dev_id, createur_id, desc, type_dev, req_resp, compo, analyse, urgence = args[6:17]
        user_nom, user_email, user_role = args[17:20]
        modal_open, confirm_open, stored_user_id, refresh = args[20:]

        triggered = ctx.triggered_id

        # Protection : si aucun trigger valide, ne rien faire
        if not triggered or not ctx.triggered:
            return no_update, no_update, no_update, no_update, no_update, no_update

        trigger_prop = ctx.triggered[0]['prop_id'].split('.')[0]

        # Fermeture notification
        if trigger_prop == "close-modal":
            return False, "", refresh + 1, confirm_open, "", stored_user_id

        # Suppression utilisateur – demande confirmation
        if "delete-user" in str(trigger_prop):
            # Vérifier que le clic est réel (pas None)
            if isinstance(triggered, dict) and triggered.get('type') == 'delete-user':
                user_id = triggered['index']
                    # Vérifier que ce n'est pas un chargement initial
                if not any(delete_ns):  # Si tous les n_clicks sont None/0
                    return no_update, no_update, no_update, no_update, no_update, no_update
                with get_db_connection() as conn:
                    c = conn.cursor()
                    c.execute("SELECT nom FROM users WHERE id = ?", (user_id,))
                    name = c.fetchone()
                if name:
                    return modal_open, "", refresh, True, f"Supprimer l'utilisateur '{name[0]}' ?", user_id
            return no_update, no_update, no_update, no_update, no_update, no_update

        # Confirmation suppression
        if trigger_prop == "confirm-delete" and stored_user_id:
            with get_db_connection() as conn:
                conn.execute("DELETE FROM users WHERE id = ?", (stored_user_id,))
                conn.commit()
            return modal_open, "Utilisateur supprimé", refresh + 1, False, "", None

        # Annulation suppression
        if trigger_prop == "cancel-delete":
            return modal_open, "", refresh, False, "", None

        # Ajout utilisateur
        if trigger_prop == "add-user-btn":
            if not user_nom:
                return True, "❌ Nom obligatoire", refresh, confirm_open, "", stored_user_id
            try:
                with get_db_connection() as conn:
                    conn.execute("INSERT INTO users (nom, email, role) VALUES (?, ?, ?)",
                                (user_nom, user_email or '', user_role or 'Utilisateur'))
                    conn.commit()
                return True, f"✅ Utilisateur '{user_nom}' ajouté !", refresh + 1, confirm_open, "", stored_user_id
            except sqlite3.IntegrityError:
                return True, f"❌ Nom '{user_nom}' déjà utilisé", refresh, confirm_open, "", stored_user_id

        # Création ticket
        if trigger_prop == "submit-btn":
            if not all([titre, type_ticket, createur_id, urgence]):
                return True, "❌ Champs obligatoires manquants (*)", refresh, confirm_open, "", stored_user_id
            if type_ticket == "child" and not parent_id:
                return True, "❌ Ticket parent requis pour un child", refresh, confirm_open, "", stored_user_id

            with get_db_connection() as conn:
                c = conn.cursor()
                c.execute('''
                    INSERT INTO tickets (
                        titre, type_ticket, parent_id, developpeur_id, createur_id,
                        description, type_dev, request_response, composant, analyse, urgence
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (titre, type_ticket, parent_id, dev_id, createur_id,
                      desc, type_dev, req_resp, compo, analyse, urgence))
                ticket_id = c.lastrowid
                conn.commit()

            return True, f"✅ Ticket #{ticket_id} créé avec succès !", refresh + 1, confirm_open, "", stored_user_id

        return no_update, no_update, no_update, no_update, no_update, no_update