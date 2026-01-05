# utils.py
import dash_bootstrap_components as dbc
from dash import html, dcc


def create_urgence_display(urgence: str) -> str:
    mapping = {
        'urgent': '🔴 Urgent',
        'normal': '🟡 Normal',
        'faible': '🟢 Faible'
    }
    return mapping.get(urgence, urgence)


def load_tickets_table(search_value=None):
    from database import get_db_connection
    import pandas as pd

    with get_db_connection() as conn:
        query = '''
            SELECT 
                t.id, t.titre, t.type_ticket,
                CASE WHEN t.parent_id IS NOT NULL 
                     THEN '#' || t.parent_id || ' - ' || p.titre 
                     ELSE '-' END as parent,
                ud.nom as developpeur,
                uc.nom as createur,
                t.urgence, t.statut, t.date_creation
            FROM tickets t
            LEFT JOIN tickets p ON t.parent_id = p.id
            LEFT JOIN users ud ON t.developpeur_id = ud.id
            LEFT JOIN users uc ON t.createur_id = uc.id
            ORDER BY t.id DESC
        '''
        df = pd.read_sql_query(query, conn)

    if search_value:
        mask = df.apply(lambda row: row.astype(str).str.contains(search_value, case=False).any(), axis=1)
        df = df[mask]

    if df.empty:
        return html.P("Aucun ticket trouvé", className="text-center text-muted")

    rows = []
    for _, row in df.iterrows():
        urgence_str = create_urgence_display(row['urgence'])
        statut_color = "success" if row['statut'] == "Ouvert" else "secondary"
        toggle_text = "Fermer" if row['statut'] == "Ouvert" else "Ouvrir"
        toggle_color = "warning" if row['statut'] == "Ouvert" else "info"

        rows.append(html.Tr([
            html.Td(f"#{row['id']}"),
            html.Td(row['titre']),
            html.Td(row['type_ticket']),
            html.Td(row['parent']),
            html.Td(row['developpeur'] or '-'),
            html.Td(row['createur']),
            html.Td(urgence_str),
            html.Td([
                dbc.Badge(row['statut'], color=statut_color, className="me-2"),
                dbc.Button(
                    toggle_text,
                    id={'type': 'toggle-status', 'index': row['id']},
                    color=toggle_color,
                    size="sm"
                )
            ]),
            html.Td(row['date_creation'][:16] if row['date_creation'] else '')
        ]))

    return dbc.Table.from_dataframe(
        df,  # on ne l'utilise pas directement, mais pour la structure
        # → on reconstruit manuellement pour avoir les boutons
        # (alternative : utiliser dash_table.DataTable + custom columns)
    ) if False else dbc.Table([
        html.Thead(html.Tr([
            html.Th("ID"), html.Th("Titre"), html.Th("Type"), html.Th("Parent"),
            html.Th("Développeur"), html.Th("Créateur"), html.Th("Urgence"),
            html.Th("Statut / Action"), html.Th("Date")
        ])),
        html.Tbody(rows)
    ], bordered=True, hover=True, responsive=True, striped=True)