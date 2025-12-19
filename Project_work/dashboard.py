# Dashboard per analisi prestazioni azienda agricola
# Utilizza i dati generati dal simulatore

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, html, dcc, callback, Output, Input
import os

# Carico i dati dai CSV
# Se non esistono, avviso l'utente di eseguire prima il simulatore
if not os.path.exists('dati_produzione.csv'):
    print("Errore: file CSV non trovati.")
    print("Esegui prima simulatore_dati.py per generare i dati.")
    exit()

df_meteo = pd.read_csv('dati_meteo.csv')
df_produzione = pd.read_csv('dati_produzione.csv')
df_costi = pd.read_csv('dati_costi.csv')
df_indicatori = pd.read_csv('indicatori_aziendali.csv')

# Nomi mesi per i grafici
MESI = ['Gen', 'Feb', 'Mar', 'Apr', 'Mag', 'Giu', 
        'Lug', 'Ago', 'Set', 'Ott', 'Nov', 'Dic']

# Colori per le colture (tengo una palette semplice)
COLORI_COLTURE = {
    'grano_tenero': '#2E86AB',
    'grano_duro': '#A23B72', 
    'mais': '#F18F01',
    'orzo': '#C73E1D'
}

# Inizializzo app Dash
app = Dash(__name__)
app.title = "Dashboard Azienda Agricola"

# Layout della dashboard
app.layout = html.Div([
    
    # Intestazione
    html.Div([
        html.H1("Dashboard Azienda Agricola AgriTech"),
        html.P("Analisi prestazioni - Ferrara, Emilia-Romagna | 150 ettari")
    ], style={'textAlign': 'center', 'padding': '20px', 'backgroundColor': '#f5f5f5'}),
    
    # Selettore anno
    html.Div([
        html.Label("Seleziona anno:"),
        dcc.Dropdown(
            id='dropdown-anno',
            options=[{'label': str(a), 'value': a} for a in df_produzione['anno'].unique()],
            value=df_produzione['anno'].max(),
            style={'width': '200px'}
        )
    ], style={'padding': '20px'}),
    
    # Riga 1: KPI principali
    html.Div([
        html.Div(id='kpi-ricavi', style={'display': 'inline-block', 'width': '24%', 'textAlign': 'center', 'padding': '15px', 'backgroundColor': '#e8f4ea', 'margin': '0.5%', 'borderRadius': '8px'}),
        html.Div(id='kpi-costi', style={'display': 'inline-block', 'width': '24%', 'textAlign': 'center', 'padding': '15px', 'backgroundColor': '#fdecea', 'margin': '0.5%', 'borderRadius': '8px'}),
        html.Div(id='kpi-margine', style={'display': 'inline-block', 'width': '24%', 'textAlign': 'center', 'padding': '15px', 'backgroundColor': '#e8f0fd', 'margin': '0.5%', 'borderRadius': '8px'}),
        html.Div(id='kpi-roi', style={'display': 'inline-block', 'width': '24%', 'textAlign': 'center', 'padding': '15px', 'backgroundColor': '#fdf8e8', 'margin': '0.5%', 'borderRadius': '8px'})
    ], style={'padding': '10px'}),
    
    # Riga 2: Grafici produzione
    html.Div([
        html.Div([
            html.H3("Produzione per coltura (quintali)"),
            dcc.Graph(id='grafico-produzione')
        ], style={'display': 'inline-block', 'width': '48%', 'verticalAlign': 'top', 'padding': '10px'}),
        
        html.Div([
            html.H3("Resa per ettaro (q/ha)"),
            dcc.Graph(id='grafico-resa')
        ], style={'display': 'inline-block', 'width': '48%', 'verticalAlign': 'top', 'padding': '10px'})
    ]),
    
    # Riga 3: Grafici economici
    html.Div([
        html.Div([
            html.H3("Margine per coltura"),
            dcc.Graph(id='grafico-margine')
        ], style={'display': 'inline-block', 'width': '48%', 'verticalAlign': 'top', 'padding': '10px'}),
        
        html.Div([
            html.H3("Ripartizione costi"),
            dcc.Graph(id='grafico-costi-pie')
        ], style={'display': 'inline-block', 'width': '48%', 'verticalAlign': 'top', 'padding': '10px'})
    ]),
    
    # Riga 4: Andamento storico
    html.Div([
        html.H3("Andamento storico", style={'padding': '10px'}),
        dcc.Graph(id='grafico-storico')
    ]),
    
    # Riga 5: Dati meteo
    html.Div([
        html.H3("Condizioni meteo", style={'padding': '10px'}),
        html.Div([
            html.Div([
                dcc.Graph(id='grafico-temperatura')
            ], style={'display': 'inline-block', 'width': '48%'}),
            html.Div([
                dcc.Graph(id='grafico-precipitazioni')
            ], style={'display': 'inline-block', 'width': '48%'})
        ])
    ]),
    
    # Tabella dettaglio
    html.Div([
        html.H3("Dettaglio produzione"),
        html.Div(id='tabella-dettaglio')
    ], style={'padding': '20px'}),
    
    # Footer
    html.Div([
        html.P("Project Work - Informatica per le Aziende Digitali - Salvatore De Crisci")
    ], style={'textAlign': 'center', 'padding': '20px', 'backgroundColor': '#f5f5f5', 'marginTop': '30px'})
    
], style={'fontFamily': 'Arial, sans-serif', 'maxWidth': '1400px', 'margin': '0 auto'})


# Callback per aggiornare i KPI
@callback(
    Output('kpi-ricavi', 'children'),
    Output('kpi-costi', 'children'),
    Output('kpi-margine', 'children'),
    Output('kpi-roi', 'children'),
    Input('dropdown-anno', 'value')
)
def aggiorna_kpi(anno):
    dati = df_indicatori[df_indicatori['anno'] == anno].iloc[0]
    
    kpi_ricavi = [
        html.H4("Ricavi totali"),
        html.H2(f"€ {dati['ricavo_totale_euro']:,.0f}".replace(',', '.'))
    ]
    kpi_costi = [
        html.H4("Costi totali"),
        html.H2(f"€ {dati['costo_totale_euro']:,.0f}".replace(',', '.'))
    ]
    kpi_margine = [
        html.H4("Margine"),
        html.H2(f"€ {dati['margine_totale_euro']:,.0f}".replace(',', '.'))
    ]
    kpi_roi = [
        html.H4("ROI"),
        html.H2(f"{dati['roi_percentuale']:.1f}%")
    ]
    
    return kpi_ricavi, kpi_costi, kpi_margine, kpi_roi


# Callback grafico produzione
@callback(
    Output('grafico-produzione', 'figure'),
    Input('dropdown-anno', 'value')
)
def aggiorna_grafico_produzione(anno):
    dati = df_produzione[df_produzione['anno'] == anno]
    
    fig = px.bar(
        dati, 
        x='coltura', 
        y='produzione_totale_q',
        color='coltura',
        color_discrete_map=COLORI_COLTURE
    )
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Quintali")
    return fig


# Callback grafico resa
@callback(
    Output('grafico-resa', 'figure'),
    Input('dropdown-anno', 'value')
)
def aggiorna_grafico_resa(anno):
    dati = df_produzione[df_produzione['anno'] == anno]
    
    fig = px.bar(
        dati,
        x='coltura',
        y='resa_q_ha',
        color='coltura',
        color_discrete_map=COLORI_COLTURE
    )
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="q/ha")
    return fig


# Callback grafico margine
@callback(
    Output('grafico-margine', 'figure'),
    Input('dropdown-anno', 'value')
)
def aggiorna_grafico_margine(anno):
    dati = df_produzione[df_produzione['anno'] == anno]
    
    fig = go.Figure()
    
    # Aggiungo barre per ricavi e costi affiancate
    fig.add_trace(go.Bar(
        name='Ricavi',
        x=dati['coltura'],
        y=dati['ricavo_totale_euro'],
        marker_color='#2E86AB'
    ))
    fig.add_trace(go.Bar(
        name='Costi',
        x=dati['coltura'],
        y=dati['costo_totale_euro'],
        marker_color='#C73E1D'
    ))
    
    fig.update_layout(barmode='group', xaxis_title="", yaxis_title="Euro")
    return fig


# Callback grafico costi pie
@callback(
    Output('grafico-costi-pie', 'figure'),
    Input('dropdown-anno', 'value')
)
def aggiorna_grafico_costi(anno):
    dati = df_costi[df_costi['anno'] == anno]
    
    # Raggruppo per voce di costo
    costi_per_voce = dati.groupby('voce_costo')['costo_totale_euro'].sum().reset_index()
    
    fig = px.pie(
        costi_per_voce,
        values='costo_totale_euro',
        names='voce_costo',
        hole=0.4
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return fig


# Callback grafico storico
@callback(
    Output('grafico-storico', 'figure'),
    Input('dropdown-anno', 'value')  # non lo uso ma serve per il callback
)
def aggiorna_grafico_storico(_):
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df_indicatori['anno'],
        y=df_indicatori['ricavo_totale_euro'],
        name='Ricavi',
        mode='lines+markers',
        line=dict(color='#2E86AB', width=2)
    ))
    fig.add_trace(go.Scatter(
        x=df_indicatori['anno'],
        y=df_indicatori['costo_totale_euro'],
        name='Costi',
        mode='lines+markers',
        line=dict(color='#C73E1D', width=2)
    ))
    fig.add_trace(go.Scatter(
        x=df_indicatori['anno'],
        y=df_indicatori['margine_totale_euro'],
        name='Margine',
        mode='lines+markers',
        line=dict(color='#28a745', width=2)
    ))
    
    fig.update_layout(xaxis_title="Anno", yaxis_title="Euro", hovermode='x unified')
    return fig


# Callback grafico temperatura
@callback(
    Output('grafico-temperatura', 'figure'),
    Input('dropdown-anno', 'value')
)
def aggiorna_grafico_temperatura(anno):
    dati = df_meteo[df_meteo['anno'] == anno]
    
    fig = px.line(
        dati,
        x='mese',
        y='temperatura_media',
        markers=True
    )
    fig.update_layout(
        xaxis_title="Mese",
        yaxis_title="Temperatura (C)",
        xaxis=dict(tickmode='array', tickvals=list(range(1,13)), ticktext=MESI)
    )
    fig.update_traces(line_color='#F18F01')
    return fig


# Callback grafico precipitazioni
@callback(
    Output('grafico-precipitazioni', 'figure'),
    Input('dropdown-anno', 'value')
)
def aggiorna_grafico_precipitazioni(anno):
    dati = df_meteo[df_meteo['anno'] == anno]
    
    fig = px.bar(
        dati,
        x='mese',
        y='precipitazioni_mm'
    )
    fig.update_layout(
        xaxis_title="Mese",
        yaxis_title="Precipitazioni (mm)",
        xaxis=dict(tickmode='array', tickvals=list(range(1,13)), ticktext=MESI)
    )
    fig.update_traces(marker_color='#2E86AB')
    return fig


# Callback tabella dettaglio
@callback(
    Output('tabella-dettaglio', 'children'),
    Input('dropdown-anno', 'value')
)
def aggiorna_tabella(anno):
    dati = df_produzione[df_produzione['anno'] == anno]
    
    # Creo tabella HTML
    header = html.Tr([
        html.Th("Coltura"),
        html.Th("Superficie (ha)"),
        html.Th("Resa (q/ha)"),
        html.Th("Produzione (q)"),
        html.Th("Prezzo (€/q)"),
        html.Th("Ricavo (€)"),
        html.Th("Costo (€)"),
        html.Th("Margine (€)"),
        html.Th("Margine %")
    ])
    
    righe = [header]
    for _, row in dati.iterrows():
        riga = html.Tr([
            html.Td(row['coltura']),
            html.Td(f"{row['superficie_ha']}"),
            html.Td(f"{row['resa_q_ha']:.1f}"),
            html.Td(f"{row['produzione_totale_q']:.0f}"),
            html.Td(f"{row['prezzo_euro_q']:.2f}"),
            html.Td(f"{row['ricavo_totale_euro']:,.0f}".replace(',', '.')),
            html.Td(f"{row['costo_totale_euro']:,.0f}".replace(',', '.')),
            html.Td(f"{row['margine_euro']:,.0f}".replace(',', '.')),
            html.Td(f"{row['margine_percentuale']:.1f}%")
        ])
        righe.append(riga)
    
    tabella = html.Table(righe, style={
        'width': '100%',
        'borderCollapse': 'collapse',
        'border': '1px solid #ddd'
    })
    
    return tabella


# Avvio server
if __name__ == '__main__':
    print("Avvio dashboard...")
    print("Apri il browser su http://127.0.0.1:8050")
    app.run(debug=True)
