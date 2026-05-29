import fitz
from deep_translator import GoogleTranslator
from tkinter import (
    Tk,
    Label,
    Button,
    filedialog,
    StringVar,
    OptionMenu,
    messagebox
)

import threading
import os


IDIOMAS = {
    "Português": "pt",
    "Inglês": "en",
    "Espanhol": "es",
    "Francês": "fr",
    "Alemão": "de",
    "Italiano": "it",
    "Japonês": "ja",
    "Coreano": "ko",
    "Chinês": "zh-CN",
    "Russo": "ru",
    "Árabe": "ar"
}


class TradutorPDF:

    def __init__(self, root):

        self.root = root

        self.root.title("Tradutor de PDF PRO")
        self.root.geometry("550x320")

        self.arquivo_pdf = None

        Label(
            root,
            text="Tradutor de PDF",
            font=("Arial", 20, "bold")
        ).pack(pady=15)

        self.label_arquivo = Label(
            root,
            text="Nenhum PDF selecionado",
            wraplength=500
        )

        self.label_arquivo.pack(pady=10)

        Button(
            root,
            text="Escolher PDF",
            command=self.escolher_pdf,
            width=25,
            height=2
        ).pack(pady=10)

        Label(
            root,
            text="Idioma de destino"
        ).pack(pady=5)

        self.idioma_var = StringVar(root)
        self.idioma_var.set("Português")

        OptionMenu(
            root,
            self.idioma_var,
            *IDIOMAS.keys()
        ).pack(pady=5)

        Button(
            root,
            text="Traduzir PDF",
            command=self.iniciar_traducao,
            width=25,
            height=2
        ).pack(pady=15)

        self.status = Label(
            root,
            text="",
            fg="blue"
        )

        self.status.pack()

    def escolher_pdf(self):

        arquivo = filedialog.askopenfilename(
            filetypes=[("Arquivos PDF", "*.pdf")]
        )

        if arquivo:

            self.arquivo_pdf = arquivo

            self.label_arquivo.config(
                text=os.path.basename(arquivo)
            )

    def iniciar_traducao(self):

        if not self.arquivo_pdf:

            messagebox.showerror(
                "Erro",
                "Escolha um PDF primeiro"
            )

            return

        thread = threading.Thread(
            target=self.traduzir_pdf
        )

        thread.start()

    def traduzir_bloco(self, texto, idioma_destino):

        texto = texto.strip()

        if not texto:
            return ""

        try:

            tradutor = GoogleTranslator(
                source="auto",
                target=idioma_destino
            )

            traducao = tradutor.translate(texto)

            return traducao

        except Exception as erro:

            print("Erro tradução:", erro)

            return texto

    def quebrar_texto(self, texto, limite=3000):

        paragrafos = texto.split("\n")

        blocos = []

        bloco_atual = ""

        for p in paragrafos:

            if len(bloco_atual) + len(p) < limite:

                bloco_atual += p + "\n"

            else:

                blocos.append(bloco_atual)

                bloco_atual = p + "\n"

        if bloco_atual:
            blocos.append(bloco_atual)

        return blocos

    def traduzir_pdf(self):

        try:

            self.status.config(
                text="Abrindo PDF..."
            )

            pdf_original = fitz.open(
                self.arquivo_pdf
            )

            pdf_traduzido = fitz.open()

            idioma_destino = IDIOMAS[
                self.idioma_var.get()
            ]

            total_paginas = len(pdf_original)

            for numero_pagina in range(total_paginas):

                self.status.config(
                    text=f"Traduzindo página {numero_pagina + 1}/{total_paginas}"
                )

                pagina_original = pdf_original[
                    numero_pagina
                ]

                largura = pagina_original.rect.width
                altura = pagina_original.rect.height

                nova_pagina = pdf_traduzido.new_page(
                    width=largura,
                    height=altura
                )

                imagens = pagina_original.get_images(
                    full=True
                )

                for img in imagens:

                    xref = img[0]

                    try:

                        base_image = pdf_original.extract_image(
                            xref
                        )

                        image_bytes = base_image["image"]

                        rects = pagina_original.get_image_rects(
                            xref
                        )

                        for rect in rects:

                            nova_pagina.insert_image(
                                rect,
                                stream=image_bytes
                            )

                    except Exception as erro:

                        print("Erro imagem:", erro)

                blocos = pagina_original.get_text(
                    "blocks"
                )

                for bloco in blocos:

                    x0, y0, x1, y1, texto, *_ = bloco

                    texto = texto.strip()

                    if not texto:
                        continue

                    partes = self.quebrar_texto(texto)

                    texto_traduzido = ""

                    for parte in partes:

                        traducao = self.traduzir_bloco(
                            parte,
                            idioma_destino
                        )

                        texto_traduzido += traducao + "\n"

                    area_texto = fitz.Rect(
                        x0,
                        y0,
                        x1,
                        y1 + 100
                    )

                    tamanho_fonte = 11

                    while tamanho_fonte >= 6:

                        resultado = nova_pagina.insert_textbox(
                            area_texto,
                            texto_traduzido,
                            fontsize=tamanho_fonte,
                            fontname="helv",
                            color=(0, 0, 0),
                            align=0
                        )

                        if resultado >= 0:
                            break

                        tamanho_fonte -= 1

                print(
                    f"Página {numero_pagina + 1} concluída"
                )

            nome_saida = os.path.splitext(
                self.arquivo_pdf
            )[0] + "_traduzido.pdf"

            self.status.config(
                text="Salvando PDF..."
            )

            pdf_traduzido.save(
                nome_saida,
                garbage=4,
                deflate=True
            )

            pdf_original.close()
            pdf_traduzido.close()

            self.status.config(
                text="Tradução concluída"
            )

            messagebox.showinfo(
                "Sucesso",
                f"PDF salvo em:\n{nome_saida}"
            )

        except Exception as erro:

            print(erro)

            messagebox.showerror(
                "Erro",
                str(erro)
            )

            self.status.config(
                text="Erro durante tradução")


if __name__ == "__main__":

    root = Tk()

    app = TradutorPDF(root)

    root.mainloop()