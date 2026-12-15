import json
import tempfile
import unittest
from pathlib import Path

from app import carregar_arquivo, salvar_arquivo


class ConversaoTest(unittest.TestCase):
    def test_ids_e_numeros_via_json(self):
        formatos = [("csv", ","), ("csv", ";"), ("csv", ":"), ("csv", "~"), ("tsv", "\t")]
        for extensao, separador in formatos:
            with self.subTest(separador=separador), tempfile.TemporaryDirectory() as pasta:
                origem = Path(pasta) / f"entrada.{extensao}"
                dados = Path(pasta) / "dados.json"
                saida = Path(pasta) / f"saida.{extensao}"
                tabela = (
                    "id,total,preco,nome\n"
                    "42,0,0.25,NA\n"
                    "00123,7,,Café\n"
                    ",-2,1.5,Pão\n"
                    "00,3,2.75,Chá\n"
                )
                origem.write_text("\n" + tabela.replace(",", separador), encoding="utf-8-sig")

                salvar_arquivo(carregar_arquivo(origem), dados)
                registros = json.loads(dados.read_text(encoding="utf-8"))
                self.assertEqual([r["id"] for r in registros], ["42", "00123", None, "00"])
                self.assertEqual([r["total"] for r in registros], [0, 7, -2, 3])
                self.assertEqual([r["preco"] for r in registros], [0.25, None, 1.5, 2.75])

                salvar_arquivo(carregar_arquivo(dados), saida)
                resultado = saida.read_text(encoding="utf-8-sig")
                esperado = tabela.replace(",", "\t") if extensao == "tsv" else tabela
                self.assertEqual(resultado, esperado)

    def test_csv_de_uma_coluna(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta) / "entrada.csv"
            origem.write_text("id\n00123\n", encoding="utf-8")
            self.assertEqual(carregar_arquivo(origem).iloc[0, 0], "00123")

    def test_espaco_inseparavel_como_cabecalho(self):
        with tempfile.TemporaryDirectory() as pasta:
            for formato in ("csv", "tsv"):
                origem = Path(pasta) / f"entrada.{formato}"
                datas = ["2025-01-01 09:30:00", "2025-01-02 11:30:00"]
                for valores in [["001", "002"], ["09:30", "10:45"], datas]:
                    tabela = "\n".join(["\u00a0", *valores])
                    origem.write_text(tabela, encoding="utf-8")
                    dados = carregar_arquivo(origem)
                    self.assertEqual(dados.to_dict("list"), {"\u00a0": valores})

    def test_ponto_decimal_nao_separa_colunas(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta) / "preco.csv"
            origem.write_text("unit.price\n1.75\n", encoding="utf-8")
            dados = carregar_arquivo(origem)
            self.assertEqual(dados.to_dict("list"), {"unit.price": [1.75]})

    def test_texto_com_byte_nulo(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta) / "texto.csv"
            origem.write_bytes(b"nome,id\nA\x00B,1\n")
            self.assertEqual(carregar_arquivo(origem).iloc[0, 0], "A\x00B")

    def test_campo_longo_em_tsv(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta) / "texto.tsv"
            texto = "a" * 131073
            origem.write_text(f"id\ttexto\n001\t{texto}\n", encoding="utf-8")
            self.assertEqual(carregar_arquivo(origem).iloc[0, 1], texto)

    def test_excel_nao_corta_texto_nem_sobrescreve_destino(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta) / "texto.csv"
            destino = Path(pasta) / "saida.xlsx"
            texto = "a" * 32767
            origem.write_text(f"texto\n{texto}\n", encoding="utf-8")
            salvar_arquivo(carregar_arquivo(origem), destino)
            origem.write_text(f"texto\n{texto}b\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                salvar_arquivo(carregar_arquivo(origem), destino)
            self.assertEqual(carregar_arquivo(destino).iloc[0, 0], texto)

    def test_celula_vazia_em_coluna_unica(self):
        with tempfile.TemporaryDirectory() as pasta:
            for formato in ("csv", "tsv"):
                origem = Path(pasta) / f"ids.{formato}"
                origem.write_text('\nid\n001\n""\n002\n', encoding="utf-8")
                dados = carregar_arquivo(origem)
                self.assertEqual(dados["id"].fillna("").tolist(), ["001", "", "002"])
                salvar_arquivo(dados, origem)
                self.assertTrue(carregar_arquivo(origem).equals(dados))

    def test_cabecalho_sem_nomes_preserva_primeiro_registro(self):
        with tempfile.TemporaryDirectory() as pasta:
            for formato, sep in [("csv", ","), ("csv", "\t"), ("tsv", "\t")]:
                origem = Path(pasta) / f"entrada.{formato}"
                tabela = "  \n,\n,\n001\n002,Bia\n".replace(",", sep)
                origem.write_text(tabela, encoding="utf-8")
                dados = carregar_arquivo(origem)
                esperado = [["", ""], ["001", ""], ["002", "Bia"]]
                self.assertEqual(dados.fillna("").values.tolist(), esperado)

    def test_espacos_antes_de_uma_coluna(self):
        with tempfile.TemporaryDirectory() as pasta:
            for formato in ("csv", "tsv"):
                origem = Path(pasta) / f"entrada.{formato}"
                origem.write_text("  \nid\n001\n", encoding="utf-8")
                self.assertEqual(carregar_arquivo(origem).to_dict("list"), {"id": ["001"]})

    def test_espacos_antes_do_cabecalho(self):
        with tempfile.TemporaryDirectory() as pasta:
            casos = [("csv", "\t"), ("csv", "\u00a0"), ("csv", "\t\u00a0"), ("tsv", "\u00a0")]
            for formato, prefixo in casos:
                origem = Path(pasta) / f"entrada.{formato}"
                separador = "\t" if formato == "tsv" else ","
                tabela = "id,nome\n001,Ana\n".replace(",", separador)
                origem.write_text(prefixo + "\n" + tabela, encoding="utf-8")
                dados = carregar_arquivo(origem)
                self.assertEqual(dados.to_dict("list"), {"id": ["001"], "nome": ["Ana"]})

    def test_tabulacao_dentro_de_aspas(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta) / "entrada.csv"
            origem.write_text('\t\nid,nome\n001,"Ana\tBia"\n', encoding="utf-8")
            dados = carregar_arquivo(origem)
            self.assertEqual(dados.to_dict("list"), {"id": ["001"], "nome": ["Ana\tBia"]})

    def test_anos_separados_por_dois_pontos(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta) / "anos.csv"
            origem.write_text("\t\n2024:2025\n001:002\n", encoding="utf-8")
            dados = carregar_arquivo(origem)
            self.assertEqual(dados.to_dict("list"), {"2024": ["001"], "2025": ["002"]})

    def test_cabecalho_em_varias_linhas(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta) / "entrada.csv"
            origem.write_text('"id\nproduto";preco\n001;1,50\n', encoding="utf-8")
            dados = carregar_arquivo(origem)
            self.assertEqual(dados.to_dict("list"), {"id\nproduto": ["001"], "preco": ["1,50"]})

    def test_virgula_decimal_com_cabecalho_tabulado(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta) / "entrada.csv"
            origem.write_text("\t\n001\t1,25\n002\t2,50\n", encoding="utf-8")
            dados = carregar_arquivo(origem)
            self.assertEqual(dados.values.tolist(), [["001", "1,25"], ["002", "2,50"]])

    def test_cabecalho_com_virgula_e_segunda_coluna_entre_aspas(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta) / "entrada.csv"
            origem.write_text('valor,bruto;"id"\n1,25;001\n', encoding="utf-8")
            dados = carregar_arquivo(origem)
            self.assertEqual(dados.to_dict("list"), {"valor,bruto": ["1,25"], "id": ["001"]})

    def test_virgula_em_frase_do_rotulo(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta) / "entrada.csv"
            origem.write_text('nome "a,b";id\nAna;001\nBia;002\n', encoding="utf-8")
            dados = carregar_arquivo(origem)
            esperado = {'nome "a,b"': ["Ana", "Bia"], "id": ["001", "002"]}
            self.assertEqual(dados.to_dict("list"), esperado)

    def test_aspas_literais_nos_rotulos(self):
        with tempfile.TemporaryDirectory() as pasta:
            for formato, sep in [("csv", ";"), ("tsv", "\t")]:
                origem = Path(pasta) / f"entrada.{formato}"
                tabela = '\u00a0\narea 8";area 9"\n001;002\n'
                origem.write_text(tabela.replace(";", sep), encoding="utf-8")
                dados = carregar_arquivo(origem)
                self.assertEqual(dados.to_dict("list"), {'area 8"': ["001"], 'area 9"': ["002"]})

    def test_primeiro_registro_vazio(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta) / "ids.csv"
            origem.write_text("id\n\n001\n", encoding="utf-8")
            dados = carregar_arquivo(origem)
            self.assertEqual(dados["id"].fillna("").tolist(), ["", "001"])
