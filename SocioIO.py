import streamlit as st
import pandas as pd
import networkx as nx
import plotly.express as px
import pyvis.network as net
import streamlit.components.v1 as components
import matplotlib.colors as mcolors
import math
import json

# ----------------------------------------------------------------------
# 1. Konfigurasi Halaman
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="Analisis Jaringan Input-Output (I-O)", 
    page_icon="🕸️", 
    layout="wide"
)

st.title("🕸️ Aplikasi Analisis Jaringan Input-Output (I-O)")
st.write("Unggah file Excel (xlsx) atau CSV (N x N) Anda untuk memulai.")

# ----------------------------------------------------------------------
# 2. Fungsi-Fungsi Inti
# ----------------------------------------------------------------------

@st.cache_data
def load_raw_data(uploaded_file, header_row_index):
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file, header=header_row_index)
        elif uploaded_file.name.endswith('.xlsx'):
            df = pd.read_excel(uploaded_file, header=header_row_index)
        return df
    except Exception as e:
        st.error(f"Error file: {e}")
        return None

def get_smart_column_index(df):
    best_idx = 0
    found_text_col = False
    for i, col in enumerate(df.columns):
        sample_values = df[col].astype(str).head(5).tolist()
        non_empty = [s for s in sample_values if s.lower() != 'nan' and s.strip() != '']
        if not non_empty: continue
        is_number = all(s.replace('.','').replace(',','').isdigit() for s in non_empty)
        if not is_number:
            col_str = str(col).lower()
            if any(k in col_str for k in ['produk', 'nama', 'sektor', 'komoditas', 'category']):
                return i
            if not found_text_col:
                best_idx = i
                found_text_col = True
    return best_idx

def process_data_matrix(df, label_column_index):
    try:
        raw_names = df.iloc[:, label_column_index].astype(str).str.strip().tolist()
        valid_indices = [i for i, name in enumerate(raw_names) if name.lower() != 'nan' and name != '']
        sector_names = [raw_names[i] for i in valid_indices]
        
        seen = {}
        unique_names = []
        for name in sector_names:
            if name in seen:
                seen[name] += 1
                unique_names.append(f"{name}_{seen[name]}")
            else:
                seen[name] = 0
                unique_names.append(name)
        
        n_sectors = len(unique_names)
        start_col = label_column_index + 1
        df_numeric = df.iloc[valid_indices, start_col:]
        
        if df_numeric.shape[1] >= n_sectors:
            df_numeric = df_numeric.iloc[:, :n_sectors]
        else:
             st.warning(f"⚠️ Jumlah kolom data ({df_numeric.shape[1]}) kurang dari jumlah sektor ({n_sectors}).")
        
        df_numeric = df_numeric.apply(pd.to_numeric, errors='coerce').fillna(0)
        
        if df_numeric.shape[0] == n_sectors and df_numeric.shape[1] == n_sectors:
            df_numeric.index = [str(x) for x in unique_names]
            df_numeric.columns = [str(x) for x in unique_names]
            df_numeric[df_numeric < 0] = 0 
            return df_numeric
        else:
            st.error(f"Gagal sinkronisasi Matriks. Baris: {n_sectors}, Kolom: {df_numeric.shape[1]}.")
            return None
            
    except Exception as e:
        st.error(f"Error proses data: {e}")
        return None

@st.cache_resource
def build_graph(_df, graph_type, use_weighted_mode, binarize_threshold, remove_loops):
    df_processed = _df.copy()
    if graph_type == 'Undirected':
        df_processed = df_processed.add(df_processed.T, fill_value=0)

    if not use_weighted_mode:
        df_processed = (df_processed >= binarize_threshold).astype(int)

    create_using = nx.DiGraph() if graph_type == 'Directed' else nx.Graph()
    G = nx.from_pandas_adjacency(df_processed, create_using=create_using)
    
    if remove_loops:
        G.remove_edges_from(nx.selfloop_edges(G))
    return G

def generate_distinct_colors(n):
    colors = list(mcolors.CSS4_COLORS.values())
    colors = [c for c in colors if c not in ['#FFFFFF', '#F0F8FF', '#F5F5F5', '#000000', '#FFFFF0', '#FFF5EE', '#FFFAFA']]
    if n <= len(colors): return colors[:n]
    return (colors * (n // len(colors) + 1))[:n]

# ----------------------------------------------------------------------
# 3. Sidebar: Input & Parameter
# ----------------------------------------------------------------------
st.sidebar.header("1. Unggah Data")
uploaded_file = st.sidebar.file_uploader("Pilih file", type=["xlsx", "csv"])

G = None
df_matrix = None
use_weighted = True 

if uploaded_file is not None:
    st.sidebar.header("2. Pengaturan Data")
    header_row = st.sidebar.number_input("Baris Header (0-based)", min_value=0, value=1)
    df_raw = load_raw_data(uploaded_file, header_row)
    
    if df_raw is not None:
        cols = list(df_raw.columns)
        smart_idx = get_smart_column_index(df_raw)
        label_col = st.sidebar.selectbox("Pilih Kolom Nama Kategori/Produk:", cols, index=smart_idx)
        
        try:
            preview_data = df_raw[label_col].astype(str).head(3).tolist()
            st.sidebar.caption(f"Preview: {preview_data}")
        except: pass
        
        df_matrix = process_data_matrix(df_raw, df_raw.columns.get_loc(label_col))
        
        if df_matrix is not None and not df_matrix.empty:
            st.sidebar.info(f"✅ Matriks: **{df_matrix.shape[0]} x {df_matrix.shape[1]}** Sektor")
            
            st.sidebar.header("3. Opsi Pra-Pemrosesan")
            graph_type = st.sidebar.radio("Tipe Graf", ('Directed', 'Undirected'), index=0)
            use_weighted = st.sidebar.checkbox("Gunakan Nilai Asli (Weighted)", value=True)
            
            max_val = float(df_matrix.values.max())
            bin_thresh = 0.0
            if not use_weighted:
                bin_thresh = st.sidebar.slider("Threshold Binarisasi", 0.0, max_val, 0.0)
            
            remove_loops = st.sidebar.checkbox("Hapus Self-Loops", value=True)
            
            G = build_graph(df_matrix, graph_type, use_weighted, bin_thresh, remove_loops)
            st.session_state['graph'] = G
            st.session_state['is_weighted'] = use_weighted

st.sidebar.divider()
if st.sidebar.button("Hapus Cache & Reset"):
    st.cache_data.clear()
    st.cache_resource.clear()
    st.rerun()

# ----------------------------------------------------------------------
# 4. Tampilan Utama
# ----------------------------------------------------------------------
if 'graph' in st.session_state and df_matrix is not None:
    G = st.session_state['graph']
    is_weighted = st.session_state['is_weighted']
    
    tab_data, tab_centrality, tab_community, tab_viz = st.tabs([
        "Inspeksi Data", "Analisis Sektor Kunci", "Deteksi Komunitas", "Visualisasi Network"
    ])

    # --- TAB 1: INSPEKSI ---
    with tab_data:
        st.subheader("Matriks Data (dalam ribu rupiah)")
        st.dataframe(df_matrix.head(10))

        st.markdown("---")
        st.subheader("Heatmap Transaksi Antar Sektor")
        n_top = st.slider("Jumlah Sektor Teratas (Top-N):", 5, 100, 25)
        try:
            sector_sums = df_matrix.sum(axis=1)
            sorted_idx = sector_sums.sort_values(ascending=False).index
            top_n_idx = sorted_idx[:n_top]
            df_heatmap = df_matrix.loc[top_n_idx, top_n_idx]
            
            fig = px.imshow(
                df_heatmap,
                labels=dict(x="Sektor Pembeli", y="Sektor Penjual", color="Nilai"),
                aspect="auto",
                color_continuous_scale="Viridis"
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                xaxis_tickangle=-45,
                height=800,
                margin=dict(b=150, r=150)
            )
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Gagal membuat heatmap: {e}")

    # --- TAB 2: SENTRALITAS (LAYOUT FIXED) ---
    with tab_centrality:
        st.subheader("Analisis Sektor Kunci")
        measure = st.selectbox("Pilih Metrik:", ["Degree Centrality", "Betweenness Centrality", "Eigenvector Centrality"])
        
        # Info Edukasi
        if measure == "Degree Centrality":
            st.info("ℹ️ **Degree Centrality:** Mengukur volume transaksi langsung (Input + Output). Menunjukkan sektor paling sibuk.")
        elif measure == "Betweenness Centrality":
            st.info("ℹ️ **Betweenness Centrality:** Mengukur peran sektor sebagai 'jembatan'. Sektor ini krusial untuk rantai pasok.")
        elif measure == "Eigenvector Centrality":
            st.info("ℹ️ **Eigenvector Centrality:** Mengukur koneksi ke sektor-sektor penting lainnya. Menunjukkan pengaruh strategis.")

        if st.button("Hitung Sentralitas"):
            with st.spinner("Menghitung..."):
                try:
                    w = 'weight' if is_weighted else None
                    if measure == "Degree Centrality": res = nx.degree_centrality(G)
                    elif measure == "Betweenness Centrality": res = nx.betweenness_centrality(G, weight=w)
                    elif measure == "Eigenvector Centrality": res = nx.eigenvector_centrality(G, max_iter=1000, weight=w)
                    
                    df_res = pd.DataFrame.from_dict(res, orient='index', columns=['Score']).sort_values('Score', ascending=False)
                    
                    # 1. Tampilkan Tabel (Full Width)
                    st.write("#### Tabel Skor Sentralitas (Top 20)")
                    st.dataframe(df_res.head(20), use_container_width=True)
                    
                    st.markdown("---")
                    
                    # 2. Tampilkan Grafik (Full Width di Bawah)
                    st.write(f"#### Grafik Distribusi {measure} (Top 20 Sektor)")
                    df_chart = df_res.head(20)
                    
                    fig_bar = px.bar(
                        df_chart, 
                        x=df_chart.index, 
                        y='Score', 
                        color='Score', 
                        color_continuous_scale='Viridis',
                        text_auto='.4f', # Menampilkan angka di atas batang (4 desimal)
                        labels={'index': 'Nama Sektor', 'Score': 'Skor Sentralitas'}
                    )
                    
                    # Styling: Taruh teks di luar batang agar terbaca
                    fig_bar.update_traces(textposition='outside')
                    
                    fig_bar.update_layout(
                        xaxis_tickangle=-45, 
                        height=600, 
                        plot_bgcolor='rgba(0,0,0,0)',
                        yaxis=dict(showgrid=True, gridcolor='lightgray') # Tambah grid tipis
                    )
                    
                    st.plotly_chart(fig_bar, use_container_width=True)

                except Exception as e: st.error(f"Gagal: {e}")

    # --- TAB 3: KOMUNITAS ---
    with tab_community:
        st.subheader("Deteksi Komunitas (Louvain)")
        if st.button("Jalankan Deteksi"):
            with st.spinner("Mencari klaster..."):
                try:
                    comms = list(nx.community.louvain_communities(G, weight='weight' if is_weighted else None))
                    st.session_state['communities_result'] = comms
                    comm_map = {node: i for i, comm in enumerate(comms) for node in comm}
                    nx.set_node_attributes(G, comm_map, 'group')
                    st.session_state['graph'] = G 
                except Exception as e: st.error(f"Gagal: {e}")

        if 'communities_result' in st.session_state:
            comms = st.session_state['communities_result']
            st.success(f"Ditemukan {len(comms)} Komunitas!")
            for i, comm in enumerate(comms):
                with st.expander(f"Komunitas {i+1} ({len(comm)} anggota)"):
                    st.write(", ".join([str(x) for x in comm]))

    # --- TAB 4: VISUALISASI ---
    with tab_viz:
        st.subheader("Visualisasi Interaktif")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            node_list = sorted([str(n) for n in G.nodes])
            selected_focus = st.selectbox("🎯 Fokus pada Sektor Tertentu:", ["Tampilkan Semua"] + node_list)
            node_scale_factor = st.slider("Sensitivitas Ukuran Node:", 10, 200, 80)
        
        with col2:
            w_vals = [d.get('weight', 0) for u, v, d in G.edges(data=True)] if is_weighted else []
            v_max = max(w_vals) if w_vals else 1.0
            
            edge_scale_factor = st.slider("Skala Ketebalan Garis:", 0.05, 5.0, 0.2)
            v_thresh = st.slider("Filter Nilai Kecil (Edge)", 0.0, float(v_max), float(v_max*0.01))

        with col3:
            size_metric_options = ["Total Nilai Transaksi", "Degree Centrality", "Eigenvector Centrality"]
            selected_metric_size = st.selectbox("Atur Ukuran Node Berdasarkan:", size_metric_options)
            layout_mode = st.radio("Mode Tata Letak:", ["Fisika (Acak/Otomatis)", "Lingkaran Terurut"])

        with st.spinner("Merender graf..."):
            G_viz = G.copy()
            
            if is_weighted:
                rem = [(u, v) for u, v, d in G_viz.edges(data=True) if d.get('weight', 0) < v_thresh]
                G_viz.remove_edges_from(rem)
            
            if selected_focus != "Tampilkan Semua":
                target = selected_focus
                if target not in G_viz.nodes: target = str(target)
                if G.is_directed():
                    nb = list(G_viz.predecessors(target)) + list(G_viz.successors(target))
                else:
                    nb = list(G_viz.neighbors(target))
                G_viz = G_viz.subgraph(set(nb + [target]))
            else:
                G_viz.remove_nodes_from(list(nx.isolates(G_viz)))

            # Hitung Metrik Node
            node_scores = {}
            tooltip_prefix = "Nilai"
            w_param = 'weight' if is_weighted else None

            if selected_metric_size == "Total Nilai Transaksi":
                if G_viz.is_directed():
                    node_scores = dict(G_viz.in_degree(weight=w_param))
                    tooltip_prefix = "Total Input"
                else:
                    node_scores = dict(G_viz.degree(weight=w_param))
                    tooltip_prefix = "Total Transaksi"
            elif selected_metric_size == "Degree Centrality":
                node_scores = nx.degree_centrality(G_viz)
                tooltip_prefix = "Degree Score"
            elif selected_metric_size == "Eigenvector Centrality":
                try: node_scores = nx.eigenvector_centrality(G_viz, max_iter=1000, weight=w_param)
                except: node_scores = {n:1 for n in G_viz.nodes}
                tooltip_prefix = "Eigenvector Score"

            vals = list(node_scores.values())
            if vals:
                min_s, max_s = min(vals), max(vals)
            else:
                min_s, max_s = 0, 1
            
            def get_scaled_size(val):
                if max_s == min_s: return 20
                norm = (val - min_s) / (max_s - min_s)
                return 10 + (norm * node_scale_factor)

            # Setup Pyvis
            nt = net.Network(height="750px", width="100%", bgcolor="#FFFFFF", font_color="#262730", cdn_resources="in_line")
            
            # Layout
            positions = {}
            if layout_mode == "Lingkaran Terurut":
                sorted_nodes = sorted(G_viz.nodes(), key=lambda n: node_scores.get(n, 0), reverse=True)
                positions = nx.shell_layout(G_viz, nlist=[sorted_nodes])
                pyvis_options = { "physics": { "enabled": False } }
            else:
                pyvis_options = {
                    "physics": {
                        "repulsion": {
                            "centralGravity": 0.0,
                            "springLength": 250,
                            "springConstant": 0.01,
                            "nodeDistance": 250,
                            "damping": 0.09
                        },
                        "solver": "repulsion"
                    }
                }

            if G_viz.is_directed():
                pyvis_options["edges"] = {
                    "smooth": { "type": "curvedCW", "roundness": 0.2 },
                    "arrows": { "to": { "enabled": True, "scaleFactor": 0.5 } }
                }
            nt.set_options("var options = " + json.dumps(pyvis_options))

            # Konstruksi Manual
            uniq_cols = generate_distinct_colors(len(G_viz.nodes))
            nodes_list = list(G_viz.nodes())
            cmap = {node: c for node, c in zip(nodes_list, uniq_cols)}
            
            scale = 1000
            for node in G_viz.nodes():
                color = "#007bff"
                group = G_viz.nodes[node].get('group')
                # Prioritaskan warna unik, abaikan grup
                color = cmap.get(node, "#007bff")
                
                if selected_focus != "Tampilkan Semua" and str(node) == str(selected_focus):
                    color = "#FF4500" 

                score = node_scores.get(node, 0)
                size = get_scaled_size(score)
                
                if selected_metric_size == "Total Nilai Transaksi": fmt = f"{score:,.0f}"
                else: fmt = f"{score:.4f}"
                
                title = f"{tooltip_prefix}: {fmt}"
                
                x, y = None, None
                if layout_mode == "Lingkaran Terurut" and node in positions:
                    x = positions[node][0] * scale
                    y = positions[node][1] * scale

                # Hapus parameter 'group' agar warna unik tidak tertimpa
                nt.add_node(
                    node, label=str(node), title=title, size=size, color=color, x=x, y=y,
                    font={"size": 20, "color": "#333333", "strokeWidth": 4, "strokeColor": "#ffffff"},
                    shadow=True
                )

            for u, v, data in G_viz.edges(data=True):
                weight = data.get('weight', 1)
                width = 0.5 + (math.log(weight + 1) * edge_scale_factor)
                title = f"Nilai: {weight:,.2f}"
                nt.add_edge(u, v, width=width, title=title, color={"color": "#bdbdbd", "highlight": "#000000"})

            try: components.html(nt.generate_html(), height=800)
            except Exception as e: st.error(f"Gagal visualisasi: {e}")
else:
    st.info("Silakan unggah file di sidebar.")