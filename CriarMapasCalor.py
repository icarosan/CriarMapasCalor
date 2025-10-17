import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import glob
from PIL import Image


def criar_mapa_calor_transparente(
        caminho_arquivo_txt: str,
        caminho_saida_imagem: str,
        largura_canvas_px: int,
        altura_canvas_px: int,
        dpi: int,
        alpha: float,
        recortar_vazios: bool  # <-- NOVO PARÂMETRO
):
    """
    Gera um mapa de calor, com a opção de tornar as áreas sem dados totalmente transparentes.
    """
    try:
        df = pd.read_csv(caminho_arquivo_txt, sep=',', header=None, names=['x', 'y'], on_bad_lines='warn')
        df.dropna(inplace=True)
        df['x'] = pd.to_numeric(df['x'])
        df['y'] = pd.to_numeric(df['y'])
    except Exception as e:
        print(f"  └─ ERRO ao ler o arquivo de dados: {e}")
        return False

    if df.empty:
        print("  └─ AVISO: Nenhum dado válido encontrado.")
        return False

    print(f"  ├─ {len(df)} pontos lidos. Gerando mapa de calor base...")

    limiar_de_densidade = 0.05 if recortar_vazios else 0

    figsize_polegadas = (largura_canvas_px / dpi, altura_canvas_px / dpi)
    fig, ax = plt.subplots(figsize=figsize_polegadas, dpi=dpi)

    sns.kdeplot(
        data=df, x='x', y='y', fill=True, cmap="rocket_r",
        bw_adjust=0.5, ax=ax, alpha=alpha,
        thresh=limiar_de_densidade  # <-- Usa o limiar definido
    )

    ax.set_xlim(0, 1920)
    ax.set_ylim(1080, 0)

    plt.axis('off')
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

    plt.savefig(caminho_saida_imagem, dpi=dpi, transparent=True)
    plt.close(fig)
    return True

def sobrepor_imagens(caminho_base: str, caminho_heatmap: str, caminho_final: str):
    try:
        imagem_base = Image.open(caminho_base).convert('RGBA')
        heatmap = Image.open(caminho_heatmap).convert('RGBA')
        if imagem_base.size != heatmap.size:
            heatmap = heatmap.resize(imagem_base.size, Image.Resampling.LANCZOS)
        imagem_final = Image.alpha_composite(imagem_base, heatmap)
        imagem_final.save(caminho_final)
        print(
            f"  └─ ✔ Sobreposição criada com as dimensões originais ({imagem_base.size[0]}x{imagem_base.size[1]}) e salva em: {caminho_final}")
    except Exception as e:
        print(f"  └─ ERRO durante a sobreposição: {e}")


def processar_em_lote(
        pasta_dados: str,
        pasta_imagens: str,
        pasta_saida: str,
        largura_canvas: int,
        altura_canvas: int,
        dpi_saida: int,
        alpha_heatmap: float,
        recortar_vazios: bool  # <-- Passa o novo parâmetro
):
    print(f"Procurando por arquivos .txt em '{pasta_dados}'...")
    padrao_busca = os.path.join(pasta_dados, '*.txt')
    lista_arquivos_txt = glob.glob(padrao_busca)
    if not lista_arquivos_txt:
        print("Nenhum arquivo .txt foi encontrado.")
        return
    print(f"Encontrados {len(lista_arquivos_txt)} arquivos. Iniciando processamento...")
    print("-" * 50)
    for caminho_txt in lista_arquivos_txt:
        nome_arquivo = os.path.basename(caminho_txt)
        nome_base, _ = os.path.splitext(nome_arquivo)
        print(f"Processando: {nome_arquivo}")
        caminho_saida_final = os.path.join(pasta_saida, f"{nome_base}.png")
        sucesso = criar_mapa_calor_transparente(
            caminho_txt, caminho_saida_final, largura_canvas, altura_canvas,
            dpi_saida, alpha_heatmap, recortar_vazios  # <-- Passa o novo parâmetro
        )
        if not sucesso:
            continue
        imagem_base_encontrada = None
        for ext in ['.png', '.jpg', '.jpeg']:
            caminho_teste = os.path.join(pasta_imagens, nome_base + ext)
            if os.path.exists(caminho_teste):
                imagem_base_encontrada = caminho_teste
                break
        if imagem_base_encontrada:
            print(f"  ├─ Imagem base correspondente encontrada: {os.path.basename(imagem_base_encontrada)}")
            sobrepor_imagens(imagem_base_encontrada, caminho_saida_final, caminho_saida_final)
        else:
            print(
                f"  └─ AVISO: Nenhuma imagem correspondente em '{pasta_imagens}'. Salvando apenas o heatmap transparente.")
    print("-" * 50)
    print("✔ Processamento em lote concluído!")


# ==============================================================================
# BLOCO DE EXECUÇÃO PRINCIPAL
# ==============================================================================
if __name__ == '__main__':
    PASTA_DE_DADOS = 'dados_txt'
    PASTA_DE_IMAGENS = 'imagens'
    PASTA_DE_SAIDA = 'heatmaps_gerados'

    LARGURA_CANVAS_PX = 1920
    ALTURA_CANVAS_PX = 1080

    DPI_IMAGEM = 150
    ALPHA_HEATMAP = 0.6

    TRANSPARENCIA_TOTAL_VAZIOS = True

    if not os.path.isdir(PASTA_DE_DADOS):
        print(f"ERRO: A pasta de entrada '{PASTA_DE_DADOS}' não foi encontrada.")
    elif not os.path.isdir(PASTA_DE_IMAGENS):
        print(f"ERRO: A pasta de imagens '{PASTA_DE_IMAGENS}' não foi encontrada.")
    else:
        os.makedirs(PASTA_DE_SAIDA, exist_ok=True)
        processar_em_lote(
            PASTA_DE_DADOS, PASTA_DE_IMAGENS, PASTA_DE_SAIDA,
            LARGURA_CANVAS_PX, ALTURA_CANVAS_PX, DPI_IMAGEM,
            ALPHA_HEATMAP, TRANSPARENCIA_TOTAL_VAZIOS  # <-- Passa a nova configuração
        )