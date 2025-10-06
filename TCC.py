from customtkinter import *
import mysql.connector
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from datetime import datetime
import re
import requests
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import webbrowser
import os


tabela_itens = None
operacao = "nada"
tabelaGeral = ""
operanteExiste=""
cnpjAtual =""
valorTotal = 0.0
data1 = data2 = False
cnpjValido = False
apelidoValido = False
dadosCEP = []
framesAtivos =[]
widgetsAtivos = []
ultimoComponenteSelecionado = None
nivelDeAcesso = 0
codinomeAtual =""
camposEntradaCliente = [
    "cliente*Txt(a){E}[50]", "CEP*Txt(n){E}[9]" ,"endereco*Txt(a){E}[50]",  "bairro*Txt(a){E}[30]","cidade*Txt(a){E}[30]","UFTxt(A){E}[2]", "distritoTxt(a){E}[20]",
     "numero*Txt(n){D}[10]","complementoTxt(a){D}[20]","foneRespTxt(n){D}[14]", "CNPJTxt(n){D}[18]", "CEITxt(a){D}[50]", "IETxt(a){D}[50]"
]
camposEntradaEscritorio = [
    "nome_FantasiaTxt(a){E}[50]", "CEP*Txt(n){E}[9]", "endereco*Txt(a){E}[50]", "bairro*Txt(a){E}[30]", "cidade*Txt(a){E}[30]",
    "razao_SocialTxt(a){E}[50]", "telefone_1Txt(n){D}[14]", "telefone_2Txt(n){D}[14]", "contadorTxt(a){D}[50]","CNPJTxt(n){D}[18]"
]
camposEvento=[
    "descricao*Txt(a){E}[50]","complemento*Txt(a){E}[30]","referencia*Txt(a){E}[20]","valor*Txt(v){E}[10]"
]
camposRelacao=[
    "emissao*Txt(d){E}[10]","periodicidade_De_Controle*Txt(a){E}[1]","apelido*Txt(n){D}[50]","vencimento*Txt(d){D}[10]","observacaotxt(a){D}[50]","Qtde*Txt(n){L}[10]","codigo_Evento*Txt(n){L}[10]"
]
camposConfig =[
    "nome_Da_ContaTxt(a){D}[30]","codinomeTxt(a){D}[30]","senha_Txt(a){D}[30]"
]
entradas = {}
dadosEntrada = {}

def VALIDAR_ENTRADA(novo_valor):
    numeros = ''.join(filter(str.isdigit, novo_valor))
    if tabelaGeral == "cliente":
        return len(numeros) <= 11
    elif tabelaGeral == "empresa":
        return len(numeros) <= 14
    elif tabelaGeral == "evento":
        return len(numeros) <= 3
    return False

def VALIDAR_DOCUMENTO(busca,elemento=None):
    global itemTxt,tabelaGeral
    if elemento == None:
        tabelaGeral = "empresa"
    print("TG",tabelaGeral,elemento)
    if busca !="busca2":
        if tabelaGeral !="empresa":
            doc = ''.join(filter(str.isdigit, itemTxt.get()))
        else:
            if elemento!=None:
                if tabelaGeral != "empresa":doc = ''.join(filter(str.isdigit, elemento.get()))
                else:doc = ''.join(filter(str.isdigit, elemento))
            else:
                doc = ''.join(filter(str.isdigit, cnpjAtual))
        if tabelaGeral == "cliente":
            resultado = VALIDAR_CPF(doc)
        elif tabelaGeral == "empresa":
            resultado = VALIDAR_CNPJ(doc)
        elif tabelaGeral == "evento":
            resultado = VALIDAR_EVENTO(doc)
        else:
            resultado = False
    else:
        return True
    return resultado

def CALCULAR_CURSOR(qtd, tabela, extra=None):
    if tabela == "cliente":
        if extra == "CEP":
            if qtd <= 5:
                return qtd
            else:
                return qtd + 1
        elif extra == "TELEFONE":
            if qtd <= 2:
                return qtd + 1
            elif qtd <= 6:
                return qtd + 3
            else:
                return qtd + 4
        else:
            if qtd <= 3:
                return qtd
            elif qtd <= 6:
                return qtd + 1
            elif qtd <= 9:
                return qtd + 2
            else:
                return qtd + 3

    elif tabela == "escritorio":
        if qtd <= 2:
            return qtd
        elif qtd <= 5:
            return qtd + 1
        elif qtd <= 8:
            return qtd + 2
        elif qtd <= 12:
            return qtd + 3
        else:
            return qtd + 4

    elif tabela == "relacao":
        if qtd <= 2:
            return qtd
        elif qtd <= 4:
            return qtd + 1
        else:
            return qtd + 2

    return qtd


def FORMATAR_DOCUMENTO(event,componente,tabela,extra=None):
    if event.keysym in ("Left", "Right", "Up", "Down", "Home", "End", "Control_L", "a", "Alt_R"):
        return
    texto = ''.join(filter(str.isdigit, componente.get()))
    cursor_index = componente.index(tk.INSERT)
    digitos_antes = sum(1 for c in componente.get()[:cursor_index] if c.isdigit())
    if tabela == "cliente":
        formatado = (
            texto[:3] + ('.' if len(texto) > 3 else '') +
            texto[3:6] + ('.' if len(texto) > 6 else '') +
            texto[6:9] + ('-' if len(texto) > 9 else '') +
            texto[9:11]
        )
        if extra == "CEP":
            formatado = (
                    texto[:5] + ('-' if len(texto) > 4 else '') +
                    texto[5:9]
            )
        elif extra == "TELEFONE":
            formatado = (
                    '(' + texto[:2] + (') ' if len(texto) > 2 else '') +
                    texto[2:6] + ('-' if len(texto) > 6 else '') +
                    texto[6:12]
            )
    elif tabela == "escritorio":
        formatado = (
            texto[:2] + ('.' if len(texto) > 2 else '') +
            texto[2:5] + ('.' if len(texto) > 5 else '') +
            texto[5:8] + ('/' if len(texto) > 8 else '') +
            texto[8:12] + ('-' if len(texto) > 12 else '') +
            texto[12:14]
        )
    elif tabela == "relacao":
        formatado = (
            texto[:2] + ('/' if len(texto) > 2 else '') +
            texto[2:4] + ('/' if len(texto) > 4 else '') +
            texto[4:8]
        )
    else:
        formatado = texto
    componente.delete(0, tk.END)
    componente.insert(0, formatado)
    nova_pos = CALCULAR_CURSOR(digitos_antes,tabela,extra)
    while nova_pos < len(formatado) and formatado[nova_pos] in ('.', '-', '/','(',')'):
        nova_pos += 1
    componente.icursor(nova_pos)

def BLOQUEAR_CARACTERES(event, componente, nome=None):
    if event.state & 0x0004:
        return
    if nome:
        if "(n)" not in nome and "(v)" not in nome:
            if event.keysym == "space":
                print("aki né")
                return
    try:
        texto = componente.get()
        cursor_pos = componente.index(tk.INSERT)
        if event.keysym == "BackSpace" and cursor_pos > 0:
            if texto[cursor_pos - 1] in ('.', '-', '/'):
                novo_texto = texto[:cursor_pos - 2] + texto[cursor_pos:]
                componente.delete(0, tk.END)
                componente.insert(0, novo_texto)
                componente.icursor(cursor_pos - 2)
                return "break"
        elif event.keysym == "Delete" and cursor_pos < len(texto):
            if texto[cursor_pos] in ('.', '-', '/'):
                novo_texto = texto[:cursor_pos] + texto[cursor_pos + 2:]
                componente.delete(0, tk.END)
                componente.insert(0, novo_texto)
                componente.icursor(cursor_pos)
                return "break"

    except:
        pass
    permitirVirgula = "(v)" in nome if nome else False

    if permitirVirgula and event.char == ',':
        if ',' in texto:
            return "break"
    permitirAlphaNUm = "(a)" in nome if nome else False
    permitirAlpha = "(A)" in nome if nome else False
    permitido = event.char.isdigit() or (permitirVirgula and event.char == ',') or (permitirAlphaNUm and event.char.isalnum())or(permitirAlpha and event.char.isalpha())

    teclasLiberadas = ("BackSpace", "Left", "Right", "Delete", "Tab")
    if not permitido and event.keysym not in teclasLiberadas:
        return "break"

def VALIDAR_CPF(cpf):
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False
    soma = sum(int(cpf[i]) * (10 - i) for i in range(9))
    digito1 = (soma * 10 % 11) % 10
    if digito1 != int(cpf[9]):
        return False
    soma = sum(int(cpf[i]) * (11 - i) for i in range(10))
    digito2 = (soma * 10 % 11) % 10
    return digito2 == int(cpf[10])

def VALIDAR_CNPJ(cnpj):
    if len(cnpj) != 14 or cnpj == cnpj[0] * 14:
        return False
    pesos1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma = sum(int(cnpj[i]) * pesos1[i] for i in range(12))
    digito1 = 11 - soma % 11
    digito1 = digito1 if digito1 < 10 else 0
    if digito1 != int(cnpj[12]):
        return False
    pesos2 = [6] + pesos1
    soma = sum(int(cnpj[i]) * pesos2[i] for i in range(13))
    digito2 = 11 - soma % 11
    digito2 = digito2 if digito2 < 10 else 0
    return digito2 == int(cnpj[13])

def VALIDAR_EVENTO(evento):
    if evento !="":return True
    else: return False

def ABRIR_BANCO():
    global conexao, cursor
    conexao = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Guilherme",
        database="TCC"
    )
    cursor = conexao.cursor()

def VOLTAR(*widgets):
    global frameDados
    for widget in widgets:
        widget.destroy()

def HABILITAR_BUSCA(itemTxt,*widgets):
    itemTxt.configure(state="normal")
    for widget in widgets:
        VOLTAR(widget)
def DESABILITAR(items):
    for nome in items:
        items[nome].configure(state="disable")
def HABILITAR(items):

    for nome in items:
        items[nome].configure(state="normal")

def COMANDO_NO_BANCO(consulta):
    ABRIR_BANCO()
    cursor.execute(consulta)

    if "SELECT" in consulta:
        r = cursor.fetchall()
        return r
    else:
        conexao.commit()

def VERIFICAR_DADOS(entradas,CamposDaEntrada):
    global cnpjValido
    certo = True
    for i,nome in enumerate(CamposDaEntrada):
        if "Label" not in nome:
            if nome in CamposDaEntrada:
                valor = entradas[nome].get()
                valor = valor.replace(" ", "")
                if "(v)" in nome:
                    valor = valor.replace(',', '.')
                texto = "1"
                teste = False
                if "CNPJ" in nome:
                    if valor != "":
                        if cnpjValido != True:
                            certo = False
                if "periodicidade" in nome:
                    valor = valor.replace("-","")
                def FLOAT(valor):
                    try:
                        float(valor)
                        return True
                    except ValueError:
                        return False
                if not (("(a)" in CamposDaEntrada[i] and valor.replace(" ", "").isalnum()) or
                        ("A" in CamposDaEntrada[i] and valor.isalpha()) or
                        ("(n)" in CamposDaEntrada[i] and re.sub(r'\D', '', valor).isalnum()) or
                        ("*" not in CamposDaEntrada[i] and valor.strip() == "") or ("(v)" in CamposDaEntrada[i] and FLOAT(valor))or
                        ("(d)" in CamposDaEntrada[i] and VALIDAR_DATAS(valor) )
                ):
                    certo = False
                    print("erro-",CamposDaEntrada[i],valor)

    print("certo",certo)
    return certo

def FEEDBACK(mensagem):
        global frameDados
        top = CTkToplevel(frameDados)
        top.title("Aviso")
        top.geometry("300x150")
        top.resizable(False, False)

        top.update_idletasks()
        largura = top.winfo_screenwidth()
        altura = top.winfo_screenheight()
        x = (largura // 2) - (150)
        y = (altura // 2) - (75)
        top.geometry(f"+{x}+{y}")

        label = CTkLabel (top, text=mensagem, text_color="white", font=("Helvetica", 16)).pack()
        botao_ok = CTkButton(top,text="OK",command=top.destroy,fg_color="#2E8B57" ).pack()
        top.grab_set()

def ADICIONAR(tabela,alter=None,camposSecundario=None,item=None):
    global itemPrimario,itemTxt,dadosCEP
    if tabela == "cliente":verificador = VERIFICAR_DADOS(entradas,camposEntradaCliente)
    elif tabela == "escritorio":verificador = VERIFICAR_DADOS(entradas,camposEntradaEscritorio)
    elif tabela == "evento":verificador = VERIFICAR_DADOS(entradas, camposEvento)
    elif tabela=="relacao":verificador=True
    if verificador:
        ABRIR_BANCO()
        PEGAR_DADOS(entradas)
        insert_query = ""
        valor = ""
        try:
            if (tabela == "cliente"):
                valor = "cliente"
                insert_query = f"""INSERT INTO CLIENTE
                    (
                    cliente, endereço, Nº, complemento, bairro, distrito, cidade, UF, CEP, foneResp, CNPJ, CPF, CEI, IE)
                    VALUES (
                        '{dadosEntrada["cliente*Txt(a){E}[50]"]}','{dadosEntrada["endereco*Txt(a){E}[50]"]}','{dadosEntrada["numero*Txt(n){D}[10]"]}','{dadosEntrada["complementoTxt(a){D}[20]"]}','{dadosEntrada["bairro*Txt(a){E}[30]"]}',
                        '{dadosEntrada["distritoTxt(a){E}[20]"]}','{dadosEntrada["cidade*Txt(a){E}[30]"]}','{dadosEntrada["UFTxt(A){E}[2]"]}'
                        ,'{dadosEntrada["CEP*Txt(n){E}[9]"]}','{dadosEntrada["foneRespTxt(n){D}[14]"]}','{dadosEntrada["CNPJTxt(n){D}[18]"]}','{itemPrimario}',
                        '{dadosEntrada["CEITxt(a){D}[50]"]}','{dadosEntrada["IETxt(a){D}[50]"]}'
                        )   
                        """
            if (tabela == "escritorio"):
                valor = "escritório"
                insert_query = f"""INSERT INTO CONFIGURACOES_ESCRITORIO
                                (
                                CNPJ, nomeFantasia, razaoSocial, endereço, bairro, cidade,  CEP, telefone1, telefone2, contador)
                                VALUES (
                                   '{dadosEntrada["CNPJTxt(n){D}[18]"]}','{dadosEntrada["nome_FantasiaTxt(a){E}[50]"]}','{dadosEntrada["razao_SocialTxt(a){E}[50]"]}','{dadosEntrada["endereco*Txt(a){E}[50]"]}','{dadosEntrada["bairro*Txt(a){E}[30]"]}',
                                   '{dadosEntrada["cidade*Txt(a){E}[30]"]}','{dadosEntrada["CEP*Txt(n){E}[9]"]}','{dadosEntrada["telefone_1Txt(n){D}[14]"]}','{dadosEntrada["telefone_2Txt(n){D}[14]"]}',
                                   '{dadosEntrada["contadorTxt(a){D}[50]"]}'
                                    )
                                    """
            if (tabela == "evento"):
                valor = "evento"
                insert_query = f"""INSERT INTO eventos
                                (
                                codigo, descricao, complemento, referencia, valor)
                                VALUES (
                                   '{itemPrimario}','{dadosEntrada["descricao*Txt(a){E}[50]"]}','{dadosEntrada["complemento*Txt(a){E}[30]"]}','{dadosEntrada["referencia*Txt(a){E}[20]"]}','{dadosEntrada["valor*Txt(v){E}[10]"]}'               
                                    )
                                    """
            if (alter == "notas_despesas"):
                valor="nota"
                insert_query = f"""INSERT INTO NOTAS_DESPESAS
                                    (
                                     NºNotaCliente, apelido, emissao, vencimento, periodicidadeDeControle, observacao, totalDaNota)
                                    VALUES (
                                        '{camposSecundario["NºNotaCliente"]}','{camposSecundario["Apelido"]}','{converter_data_para_mysql(camposSecundario["Emissao"])}',
                                        '{converter_data_para_mysql(camposSecundario["Vencimento"])}','{camposSecundario["Periodicidade"][0]}','{camposSecundario["Observacao"]}','{valorTotal}'
                                        )   
                                        """
            #"NªNotaGeral": dadosEntrada["NºNotaTxt(n){E}[10]"], "CodigoEvento": item["Código Evento"],
            #"QTDE": item["Qtde"], "ITEMS": item["Items"], "Complemento": item["Complemento"], "Referencia": item[
                #"Referencial"],
            #"Valor": item["Valor"], "SubTotal": item["SubTotal"]
            if (alter == "relacao_despesas"):
                    valor="relacao Despesas"
                    valor = "relacao despesas"
                    insert_query = f"""INSERT INTO RELACAO_DESPESAS
                                    (
                                    NºNotaGeral, codigoEvento, Qtde, itens, complemento, referencia, valor, subTotal)
                                    VALUES (
                                    '{camposSecundario["NªNotaGeral"]}','{camposSecundario["CodigoEvento"]}','{camposSecundario["QTDE"]}','{camposSecundario["ITEMS"]}',
                                    '{camposSecundario["Complemento"]}','{camposSecundario["Referencia"]}','{camposSecundario["Valor"]}','{camposSecundario["SubTotal"]}'
                                            )   
                                            """
            cursor.execute(insert_query)
            conexao.commit()
            print(f"{valor} inserido com sucesso.")
            #FEEDBACK("foi")
        except Exception as e:
            print("Erro ao inserir cliente:", e)
        finally:
            cursor.close()
            conexao.close()
            if tabela!="relacao":
                CONSULTAR_BANCO("busca", tabela, item)
            #VOLTAR(frameDados)
    else:
        #FEEDBACK("invalido")
        messagebox.showerror("ATENÇÃO", f"{tabela} não atualizado \n dados inválidos ou em branco")

def CONFIRMAR_OPERCACAO(evento,tabela,itemTxt,codigoEvento=None):
    PEGAR_DADOS(entradas)
    ABRIR_BANCO()
    print("TATATATATTATAATTATA")
    global btnExcluir, btnAlterar,btnAdicionar,btnCancelar
    if (evento == "update"):
        ALTERAR(tabela,codigoEvento)
    if (evento == "delete"):
        DELETAR(tabela,codigoEvento)
    if (evento == "create"):
        ADICIONAR(tabela,None,None,itemTxt)
def DELETAR(tabela,codigoEvento=None):
    global itemPrimario,itemTxt
    #PEGAR_DADOS(entradas)
    ABRIR_BANCO()
    erro = None
    delete_query=""
    try:
        if codigoEvento:
            itemPrimario = codigoEvento
        if tabela == "cliente":
            delete_query = f"DELETE FROM CLIENTE WHERE CPF = '{itemPrimario}'"
            print("Cliente excluído com sucesso.")
        if tabela == "escritorio":
            delete_query = f"DELETE FROM CONFIGURACOES_ESCRITORIO WHERE CNPJ = '{cnpjAtual}'"
            print("Escritório excluído com sucesso.")
        if tabela == "evento":
            delete_query = f"DELETE FROM eventos WHERE codigo = '{itemPrimario}'"
            print("Evento excluído com sucesso.")
        if tabela == "config":
            delete_query = f"DELETE FROM USUARIOS WHERE REGISTRO = '{itemPrimario}'"
            print(delete_query)
            print(f"<{itemPrimario}>")
        cursor.execute(delete_query)
        conexao.commit()
    except Exception as e:
        print("Erro ao excluir cliente:", e)
        erro=True
    finally:
        cursor.close()
        conexao.close()
        try:
            HABILITAR_BUSCA(itemTxt)
        except:
            pass
        if not erro:
            VOLTAR(frameDados)
            if tabela =="config":
                EDITAR_CONTAR()
                PAINEL_ADMINISTRADOR()

            messagebox.showinfo("ATENÇÃO", f"{tabela} deletado com sucesso")

def ALTERAR(tabela,codigoEvento=None):
    global itemPrimario,codinomeAtual
    print("aki ainda foi")
    if tabela == "cliente":verificador = VERIFICAR_DADOS(entradas,camposEntradaCliente)
    elif tabela == "config":verificador = VERIFICAR_DADOS(entradas, camposConfig)
    elif tabela == "config2":verificador = True
    elif tabela == "escritorio":verificador = VERIFICAR_DADOS(entradas, camposEntradaEscritorio)
    elif tabela == "evento":verificador = VERIFICAR_DADOS(entradas, camposEvento)
    print(f"<{codigoEvento}>")
    if verificador:
        try:
            print("verif")
            if tabela !="config2":
                PEGAR_DADOS(entradas)
            ABRIR_BANCO()
            if codigoEvento:
                itemPrimario = codigoEvento
            update_query = ""
            if tabela == "cliente":
                update_query = f"""
                        UPDATE CLIENTE SET
                        cliente     = '{dadosEntrada["cliente*Txt(a){E}[50]"]}',endereço    = '{dadosEntrada["endereco*Txt(a){E}[50]"]}',Nº= '{dadosEntrada["numero*Txt(n){D}[10]"]}',
                        complemento = '{dadosEntrada["complementoTxt(a){D}[20]"]}',bairro= '{dadosEntrada["bairro*Txt(a){E}[30]"]}',distrito = '{dadosEntrada["distritoTxt(a){E}[20]"]}',
                        cidade  = '{dadosEntrada["cidade*Txt(a){E}[30]"]}',UF = '{dadosEntrada["UFTxt(A){E}[2]"]}',CEP = '{dadosEntrada["CEP*Txt(n){E}[9]"]}',foneResp = '{dadosEntrada["foneRespTxt(n){D}[14]"]}',
                        CNPJ = '{dadosEntrada["CNPJTxt(n){D}[18]"]}',CEI  = '{dadosEntrada["CEITxt(a){D}[50]"]}',IE = '{dadosEntrada["IETxt(a){D}[50]"]}'WHERE CPF = '{itemPrimario}'
                            """
            if tabela == "escritorio":
                print("ALTERAR",cnpjAtual)
                update_query = f"""
                    UPDATE CONFIGURACOES_ESCRITORIO SET
                        nomeFantasia = '{dadosEntrada["nome_FantasiaTxt(a){E}[50]"]}',razaoSocial = '{dadosEntrada["razao_SocialTxt(a){E}[50]"]}',endereço = '{dadosEntrada["endereco*Txt(a){E}[50]"]}',
                        bairro = '{dadosEntrada["bairro*Txt(a){E}[30]"]}',cidade = '{dadosEntrada["cidade*Txt(a){E}[30]"]}',CEP = '{dadosEntrada["CEP*Txt(n){E}[9]"]}',telefone1 = '{dadosEntrada["telefone_1Txt(n){D}[14]"]}',
                        telefone2 = '{dadosEntrada["telefone_2Txt(n){D}[14]"]}',contador = '{dadosEntrada["contadorTxt(a){D}[50]"]}'
                        WHERE CNPJ = '{cnpjAtual}'
                """
            if tabela == "config":
                update_query = f"""
                    UPDATE USUARIOS SET
                        registro = '{dadosEntrada["codinomeTxt(a){D}[30]"]}',nome = '{dadosEntrada["nome_Da_ContaTxt(a){D}[30]"]}',senha = '{dadosEntrada["senha_Txt(a){D}[30]"]}',
                        nivelDeAcesso = '{nivelDeAcesso}' WHERE REGISTRO = '{codinomeAtual}'
                """
                codinomeAtual = dadosEntrada["codinomeTxt(a){D}[30]"]
            if tabela == "config2":
                update_query = f"""
                    UPDATE USUARIOS SET
                        nivelDeAcesso = '{2}' WHERE REGISTRO = '{codigoEvento}'
                """
            if tabela == "evento":
                update_query = f"""
                    UPDATE eventos SET
                        descricao = '{dadosEntrada["descricao*Txt(a){E}[50]"]}',complemento = '{dadosEntrada["complemento*Txt(a){E}[30]"]}',referencia = '{dadosEntrada["referencia*Txt(a){E}[20]"]}',
                        valor = '{dadosEntrada["valor*Txt(v){E}[10]"]}'
                        WHERE codigo = '{itemPrimario}'
                """
            cursor.execute(update_query)
            conexao.commit()
            print("Cliente atualizado com sucesso.")
        except Exception as e:
            print("Erro ao atualizar cliente:", e)
        finally:
            cursor.close()
            conexao.close()
            VOLTAR(frameDados)
            if tabela == "config2":
                EDITAR_CONTAR()
                PAINEL_ADMINISTRADOR()
    else:
        messagebox.showerror("ATENÇÃO", f"{tabela} não atualizado \n dados inválidos ou em branco")

def PEGAR_DADOS(campos):
    global cliente, endereco, numero, complemento, bairro, distrito, cidade, UF, CEP, foneResp, CNPJ, itemPrimario, CEI, IE
    for i, nome in enumerate(campos):
        if ("Label" not in nome):
            dadosEntrada[nome]=entradas[nome].get()
            if "(v)" in nome:
                dadosEntrada[nome] = dadosEntrada[nome].replace(",",".")

def ATUALIZAR_SUGESTOES(campo,listbox,sugestoes,event=None):
    if event and event.keysym in ("Up", "Down", "Return", "Control_L", "a"):
        return
    texto = campo.get().strip().lower()
    listbox.delete(0, tk.END)
    resultados = [item for item in sugestoes if texto in str(item)] if texto else sugestoes
    if resultados:
        for item in resultados:
            listbox.insert(tk.END, item)
        listbox.place(x=campo.winfo_x(), y=campo.winfo_y() + campo.winfo_height())
        listbox.select_set(0)
        listbox.tkraise()
        campo.focus_set()
    else:
        listbox.place_forget()

def SELECIONAR_SUGESTAO(campo,listbox,event=None,label=None,teste=None):
    global apelidoValido
    try:
        selecionado = listbox.get(listbox.curselection())
        campo.delete(0, tk.END)
        campo.insert(0, selecionado)
        listbox.place_forget()
        if teste == None:
            campo.focus_set()
        else:
            label.configure(text=f"Cliente Selecionado: {OBTER_NOME(selecionado)}",text_color="White")

    except:
        if teste== None:
            label.configure(text="Apelido Inválido",text_color="red")
        pass

def MOVER_SELECAO(campo,listbox,event):
    try:
        index = listbox.curselection()[0]

    except IndexError:
        index = -1
    if event.keysym == "Down":
        if index < listbox.size() - 1:
            listbox.select_clear(index)
            listbox.select_set(index + 1)
            listbox.activate(index + 1)
            listbox.see(index + 1)
    elif event.keysym == "Up":
        if index > 0:
            listbox.select_clear(index)
            listbox.select_set(index - 1)
            listbox.activate(index - 1)
            listbox.see(index - 1)
    elif event.keysym == "Return":
        SELECIONAR_SUGESTAO(campo, listbox)

def OCULTAR_LISTA(campo,listbox,event=None,nome=None,label=None):
    global apelidoValido
    SELECIONAR_SUGESTAO(campo, listbox, event, label,"teste")
    frameDados.after(100, lambda:
    listbox.place_forget() if frameDados.focus_get() not in (campo, listbox) else None
                     )

def ADICIONAR_TABELA(totalLabel, qtd=None, cod=None):
    global valorTotal
    if qtd and cod != "":
        try:
            qtd_int = int(qtd)
        except ValueError:
            print("Quantidade inválida")
            return
        dadosEvento = OBTER_DADOS_EVENTO(cod)
        if not dadosEvento:
            messagebox.showerror("Erro","Evento não encontrado")
            return
        valor_unit = float(dadosEvento[0][4])

        itens = tabela_itens.get_children()

        for item in itens:
            valores = tabela_itens.item(item, "values")
            codigo_existente = valores[1]
            if codigo_existente == cod:
                try:
                    qtd_atual = int(valores[0])
                except ValueError:
                    qtd_atual = 0
                nova_qtd = qtd_atual + qtd_int
                nova_linha = (nova_qtd,) + valores[1:]
                tabela_itens.item(item, values=nova_linha)
                valorTotal += qtd_int * valor_unit
                totalLabel.configure(text=f"Valor Total R$ {FORMATAR_VALOR(valorTotal)}")
                frameDados.focus()
                return
        tabela_itens.insert("", "end", values=(qtd_int, cod, dadosEvento[0][1], dadosEvento[0][2], dadosEvento[0][3], valor_unit))
        valorTotal += qtd_int * valor_unit
        totalLabel.configure(text=f"Valor Total R$ {valorTotal:.2f}")
        frameDados.focus()

def REMOVER_TABELA(totalLabel):
    global valorTotal
    try:
        cod = entradas["codigo_Evento*Txt(n){L}[10]"].get()
        qtd_remover_str = entradas["Qtde*Txt(n){L}[10]"].get()
        if not qtd_remover_str.isdigit() or not cod:
            messagebox.showerror("ATENÇÃO", "Código ou quantidade inválidos")
            return
        qtd_remover = int(qtd_remover_str)
        if qtd_remover <= 0:
            print("Quantidade deve ser maior que zero.")
            return
        itens = tabela_itens.get_children()
        item_encontrado = None
        for item in itens:
            valores = tabela_itens.item(item, "values")
            codigo_existente = valores[1]
            if codigo_existente == cod:
                item_encontrado = item
                break

        if not item_encontrado:
            messagebox.showerror("ATENÇÃO", "Código não encontrado na tabela.")
            return

        qtd_atual = int(valores[0])
        valor_unit = float(valores[5])

        if qtd_remover > qtd_atual:
            messagebox.showerror("ATENÇÃO", f"Quantidade a remover é maior que a que há na tabela")
            return

        nova_qtd = qtd_atual - qtd_remover
        if nova_qtd == 0:
            tabela_itens.delete(item_encontrado)
        else:
            nova_linha = (nova_qtd,) + valores[1:]
            tabela_itens.item(item_encontrado, values=nova_linha)


        valorTotal -= qtd_remover * valor_unit
        if valorTotal < 0:
            valorTotal = 0
        totalLabel.configure(text=f"Valor Total R$ {valorTotal:.2f}")

        frameDados.focus()
    except Exception as e:
        print("Erro ao remover:", e)



def validar_entrada_cnpj(novo_valor,label):
    global cnpjValido
    numeros = ''.join(filter(str.isdigit, novo_valor))
    if len(numeros)==14:
        if VALIDAR_CNPJ(numeros) == False:
            label.configure(text="CNPJ inválido",text_color="red")
        else:
            if OBTER_CNPJ(novo_valor) ==  True:
                cnpjValido = True
                label.configure(text="CNPJ válido", text_color="green")
            else:
                cnpjValido = False
                label.configure(text="CNPJ já cadastrado", text_color="red")
    else:
        if len(numeros)>0:
            label.configure(text="CNPJ inválido", text_color="red")
        else:
            label.configure(text="", text_color="red")
        cnpjValido = False
    return len(numeros) <= 14

def VALIDAR_ENTRADA_CEP(valor):
    global dadosCEP
    numeros = ''.join(filter(str.isdigit, valor))
    return len(numeros)<=8

def BUSCAR_CEP(cep):
    cep = cep.replace('-', '').strip()
    if len(cep) != 8 or not cep.isdigit():
        return None

    try:
        url = f"https://viacep.com.br/ws/{cep}/json/"
        response = requests.get(url)
        if response.status_code == 200:
            dados = response.json()
            if "erro" not in dados:
                return dados
            else:
                messagebox.showerror("Erro", "CEP não encontrado")
        return None
    except:
        print("erro ao buscar o CEP")
        pass

def CEP_VALORES(v):
    dadosCEP = BUSCAR_CEP(v)
    if dadosCEP:
        for nome in entradas:
            if ("bairro" in nome or "cidade" in nome or "UF" in nome or "endere" in nome) and "bel" not in nome:
                entradas[nome].delete(0, "end")
            if "bairro" in nome and not "bel" in nome:
                entradas[nome].insert(0, dadosCEP["bairro"])
            if "cidade" in nome and not "bel" in nome:
                entradas[nome].insert(0, dadosCEP["localidade"])
            if "UF" in nome and not "bel" in nome:
                entradas[nome].insert(0, dadosCEP["uf"])
            if "endere" in nome and not "bel" in nome:
                entradas[nome].insert(0, dadosCEP["logradouro"])


def LIMITAR_ENTRADA(valor,nome):
    numeros = ''.join(filter(str.isdigit, valor))
    inicio = nome.index("[") + 1
    fim = nome.index("]")
    quantidade = nome[inicio:fim]

    return len(valor)<=int(quantidade)

def VALIDAR_DATA(valor,nome,label,campo):
    global data1,data2
    numeros = ''.join(filter(str.isdigit, valor))
    if len(numeros)==8:
        if VALIDAR_DATAS(valor):
            label.configure(text="Data válida",text_color="green")
            if "emissao" in nome:
                data1 = True
            else:
                data2 = True
        else:
            label.configure(text="Data inválida",text_color="red")
            if "emissao" in nome:
                data1 = False
            else:
                data2 = False

        if "vencimento" in nome:
            label.place(x=800, y=210)
        else:
            label.place(x=180,y=310)
    else:
        label.configure(text="")

    return len(numeros) <= 8

def VALIDAR_DATAS(data):
    try:
        datetime.strptime(data, "%d/%m/%Y")
        return True
    except ValueError:
        return False



def EDITAR_CONTAR():
    CONSULTAR_BANCO("busca2","config",None,codinomeAtual)

def MOSTRAR_SENHA(senha,botao):
    if senha.cget("show") == "":
        senha.configure(show="*")
        botao.configure(text="👁")
    else:
        senha.configure(show="")
        botao.configure(text="🚫")

def EXCLUIR_USUARIO(tabela,registro):
    resposta = messagebox.askyesno("Confirmação", "Você realmente deseja excluir este usuário?")
    if resposta:
        DELETAR(tabela,registro)
        print("Usuário será deletado!")
    else:
        print("Operação cancelada.")

def PROMOVER_USUARIO(tabela,registro):
    resposta = messagebox.askyesno("Confirmação", "Você realmente deseja tornar este usuário um adminnistrador?")
    if resposta:
        ALTERAR(tabela, registro)
        print("Usuário se tornou um Adminnistrador!")
    else:
        print("Operação cancelada.")
def PAINEL_ADMINISTRADOR():
    usuarios=(COMANDO_NO_BANCO(f"SELECT * FROM USUARIOS WHERE REGISTRO != '{codinomeAtual}'"))
    VOLTAR(*widgetsAtivos)

    frameAdmin = CTkScrollableFrame(frameDados,height=600,width=100,fg_color="#2B2B2B",scrollbar_fg_color="white",scrollbar_button_color="black",)
    frameAdmin.pack(side="top",fill="x")
    widgetsAtivos.append(frameAdmin)
    framesAtivos.append(frameAdmin)
    for usuario in usuarios:
        frameUsuario = CTkFrame(frameAdmin,height=150,width=100,fg_color="#2B2B2B",border_color="white",border_width=1)
        frameUsuario.pack_propagate(False)
        texto = f"Usuário: {usuario[0]}\nNome: {usuario[1]}\nNível De Acesso: {usuario[3]}"
        label = CTkLabel(frameUsuario,text=texto,text_color="White",anchor="w", justify="left",font=("Helvetica", 18))
        frameUsuario.pack(fill="x",pady=1)
        label.pack(fill="x", padx=10, pady=10)

        frameBotoes = CTkFrame(frameUsuario, fg_color="transparent")
        print("PV",usuario[3])
        if usuario[3] != 2:
            btnPromover = CTkButton(frameBotoes, text="Tornar Admin",command=lambda registro=usuario[0]: PROMOVER_USUARIO("config2", registro),fg_color="#2B2B2B",border_color="white",border_width=1,hover_color="#808080")
            btnPromover.pack(pady=3)
        btnDeletar = CTkButton(frameBotoes,text="Deletar",command=lambda registro=usuario[0]:EXCLUIR_USUARIO("config",registro),fg_color="#2B2B2B",border_color="white",border_width=1,hover_color="#808080")
        frameBotoes.place(x=435,y=5)
        btnDeletar.pack(pady=4)

def CRIAR_WIDGETS(campos,tabela):
    global frame
    global tabela_itens
    RESETAR()
    colunas = ("Qtde", "Código Evento", "Items","Complemento","Referencial","Valor")
    if tabela=="relacao":
        frame_tabela = tk.Frame(frameDados)
        frame_tabela.place(x=55, y=530)
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview",background="#2e2e2e",  foreground="#ffffff", fieldbackground="#2e2e2e",  font=("Helvetica", 12),rowheight=25)
        style.configure("Treeview.Heading",background="#444444", foreground="#e0e0e0",  font=("Helvetica", 12, "bold"))
        style.layout("Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])
        style.map('Treeview', background=[('selected', '#555555')])
        tabela_itens = ttk.Treeview(frame_tabela, columns=colunas, show="headings", height=12)
        for col in colunas:
            tabela_itens.heading(col, text=col)
            if "Qtde" in col:
                tabela_itens.column(col, width=80)
            elif "Código" in col:
                tabela_itens.column(col, width=150)
            elif "Valor" in col or "Items" in col:
                tabela_itens.column(col, width=150)
            else:
                tabela_itens.column(col, width=470)
        scrollbar_vertical = ttk.Scrollbar(frame_tabela, orient="vertical", command=tabela_itens.yview)
        tabela_itens.configure(yscrollcommand=scrollbar_vertical.set)
        tabela_itens.grid(row=0, column=0)
        scrollbar_vertical.grid(row=0, column=1, sticky="ns")
        tabela_itens.tag_configure('oddrow', background='#323232')
        tabela_itens.tag_configure('evenrow', background='#2a2a2a')
    if tabela =="relacao":
        xe = 180
        xd = 800
        ye = yd = 60
    else:
        xe = 30
        xd = 400
        ye = yd = 60
    for i, nome in enumerate(campos):
        if "UF" not in nome and "periodicidade" not in nome:
            texto_label = nome[:-13].upper()
        else:
            texto_label = nome[:-12].upper()
        if "_" in texto_label:
            texto_label = texto_label.replace("_"," ")
        if tabela!="relacao":
            entradas[nome] = CTkEntry(frameDados, placeholder_text=texto_label, width=200, height=35, corner_radius=12)
            campo = entradas[nome]
            vcE = (janela.register(lambda v,n=nome: LIMITAR_ENTRADA(v,n)), '%P')
            campo.configure(validate = "key",validatecommand=vcE)
            widgetsAtivos.append(entradas[nome])
            widgetsAtivos.append(campo)
        else:
            try:
                frame.destroy()
            except:
                pass
            entradas[nome] = CTkEntry(frameDados, placeholder_text=texto_label, width=300, height=50, corner_radius=12)
            if "emissao" in nome or "vencimento" in nome:
                campoData = entradas[nome]
                labelDataVálida = CTkLabel(frameDados,text="TESTE")
                vcD = (janela.register(lambda v, n=nome,c=campoData: VALIDAR_DATA(v, n,labelDataVálida,campoData)), '%P')
                campoData.configure(validate="key", validatecommand=vcD)
                campoData.bind("<FocusOut>", lambda event: labelDataVálida.configure(text="") if labelDataVálida.cget("text_color") == "green" else None)
                campoData.bind("<KeyRelease>", lambda event,c=campoData: FORMATAR_DOCUMENTO(event, c, tabela))
                campoData.bind("<KeyPress>", lambda event,c=campoData: BLOQUEAR_CARACTERES(event, c))
        if "senha" in nome:
            entradas[nome].configure(show="*")
            btnSenha = CTkButton(frameDados,text="👁",width=30,height=30,command= lambda:MOSTRAR_SENHA(entradas[nome],btnSenha),fg_color="#1f1f1f",text_color="white",corner_radius=15,font=("Helvetica", 22),border_width=1,border_color="white")
            btnSenha.place(x=610,y=220)
            widgetsAtivos.append(btnSenha)
        entradas[nome + "Label"] = CTkLabel(frameDados, text=texto_label, text_color="white", font=("Helvetica", 14,"bold"))
        widgetsAtivos.append(entradas[nome + "Label"] )
        campoAtual = entradas[nome]
        entradas[nome].bind("<KeyPress>", lambda event,c = campoAtual, n=nome: BLOQUEAR_CARACTERES(event,c ,n))
        if "(n)" in nome:
            if "CNPJ" in nome:
                cnpjEntry = entradas[nome]
                cnpjEntry.bind("<KeyPress>", lambda event: BLOQUEAR_CARACTERES(event, cnpjEntry))
                cnpjEntry.bind("<KeyRelease>", lambda event: FORMATAR_DOCUMENTO(event, cnpjEntry, "escritorio"))
                validolabel = CTkLabel(frameDados, text="", width=50, height=10, text_color="white",
                                       font=("Helvetica", 12))
                vc = (janela.register(lambda v: validar_entrada_cnpj(v, validolabel)), '%P')
                cnpjEntry.configure(validate="key", validatecommand=vc)
                cnpjEntry.bind("<FocusOut>",lambda event: validolabel.configure(text="") if validolabel.cget("text_color") == "green" else None)
            if "CEP" in nome:
                cepEntry = entradas[nome]
                #cepEntry.bind("<Return>", lambda event: CEP_VALORES(cepEntry.get()))
                cepEntry.bind("<KeyPress>", lambda event: BLOQUEAR_CARACTERES(event, cepEntry))
                cepEntry.bind("<KeyRelease>", lambda event: FORMATAR_DOCUMENTO(event, cepEntry, "cliente","CEP"))
                vp = (janela.register(lambda v: VALIDAR_ENTRADA_CEP(v)), '%P')
                cepEntry.configure(validate="key", validatecommand=vp)
                cepEntry.bind("<FocusIn>", lambda event: btnBuscarCEP.place(x=240,y=140))
                cepEntry.bind("<FocusOut>", lambda event: btnBuscarCEP.place_forget())
            if "fone_1" in nome:
                teleEntry1 = entradas[nome]
                teleEntry1.bind("<KeyRelease>", lambda event: FORMATAR_DOCUMENTO(event, teleEntry1, "cliente", "TELEFONE"))
            if "fone" in nome:
                teleEntry = entradas[nome]
                teleEntry.bind("<KeyRelease>", lambda event: FORMATAR_DOCUMENTO(event, teleEntry, "cliente", "TELEFONE"))

        if "{E}" in nome:
            entradas[nome].place(x=xe, y=ye)
            if "CEP" in nome:
                #cepEntry.bind("<Return>", lambda event: CEP_VALORES(cepEntry.get()))
                btnBuscarCEP = CTkButton(frameDados,text="Buscar🔎",width=100,height=30,fg_color="#2B2B2B", text_color="white",
                                         font=("Helvetica", 14,"bold"), hover_color="#808080",border_width=2, border_color="gray",
                                         command=lambda : CEP_VALORES(cepEntry.get()))
                btnBuscarCEP.place(x=xe+210, y=ye)
                btnBuscarCEP.place_forget()
            entradas[nome + "Label"].place(x=xe, y=ye - 30)
            if tabela == "relacao":
                ye = ye + 100
            else:
                ye = ye + 80

        elif "{D}" in nome:
            entradas[nome].place(x=xd, y=yd)
            entradas[nome + "Label"].place(x=xd, y=yd - 30)
            if "CNPJ" in nome :
                validolabel.place(x=xd,y=yd+35)

            if tabela == "relacao":
                yd = yd + 100
            else:
                yd = yd + 80
            # ----------------------------------------------------------------------------------------------------------
        elif "{L}" in nome:
            entradas[nome].place(x=xe, y=ye)
            if "codigo" in nome:
                entradas[nome].configure(width=150, height=35)
            else:
                entradas[nome].configure(width=100, height=35)
                btnAdicionar = CTkButton(frameDados, text="Adicionar", width=75, height=35, text_color="white",
                                         font=("Helvetica", 14, "bold"),
                                         command=lambda: ADICIONAR_TABELA(totalLabel, entradas["Qtde*Txt(n){L}[10]"].get(),
                                                                          entradas["codigo_Evento*Txt(n){L}[10]"].get()),
                                         fg_color="#2B2B2B", hover_color="#3CB371",
                                         border_width=2, border_color="green")
                btnRemover = CTkButton(frameDados, text="Remover", width=75, height=35, text_color="white",
                                       font=("Helvetica", 14, "bold"), fg_color="#2B2B2B", hover_color="#CD5C5C",
                                       border_width=2, border_color="#B22222",
                                       command=lambda: REMOVER_TABELA(totalLabel))
                BOTOES_SALVAR(frameDados)
                btnAdicionar.place(x=490, y=460)
                btnRemover.place(x=580, y=460)
            entradas[nome + "Label"].place(x=xe, y=ye - 40)
            xe = xe + 150
        if "apelido" in nome:
            sugestoes = OBTER_APELIDO()
            sugestoes = [item[0] for item in sugestoes]
            campo = entradas[nome]
            nomear = nome
            labelApelido = CTkLabel (frameDados,text="",text_color="white", font=("Helvetica", 22))
            labelApelido.place(x=20,y=950)
            vcA = (janela.register(lambda v: VALIDAR_APELIDO(v, sugestoes,labelApelido)), '%P')
            campo.configure(validate="key", validatecommand=vcA)
            campo.bind("<KeyRelease>", lambda event: ATUALIZAR_SUGESTOES(campo, listbox, sugestoes, event))
            campo.bind("<FocusIn>", lambda event: ATUALIZAR_SUGESTOES(campo, listbox, sugestoes, event))
            campo.bind("<FocusOut>", lambda event: OCULTAR_LISTA(campo, listbox, event,nomear,labelApelido))
            campo.bind("<Down>", lambda event: MOVER_SELECAO(campo, listbox, event))
            campo.bind("<Up>", lambda event: MOVER_SELECAO(campo, listbox, event))
            campo.bind("<Return>", lambda event: SELECIONAR_SUGESTAO(campo, listbox, event,labelApelido))
            listbox = tk.Listbox(frameDados, width=45, height=5)
            listbox.bind("<ButtonRelease-1>", lambda event: SELECIONAR_SUGESTAO(campo, listbox, event,labelApelido))

            totalLabel = CTkLabel(frameDados, text=f"Valor Total R$ {valorTotal:.2f}", width=50, height=80,
                                  text_color="white", font=("Helvetica", 16, "bold"))
            totalLabel.place(x=1360, y=450)
        if "periodicidade" in nome:
            sugestoes2 = ["E - Esporadico", "Q - Quinzenal", "M - Mensal"]
            campo2 = entradas[nome]
            campo2.bind("<KeyRelease>", lambda event: ATUALIZAR_SUGESTOES(campo2, listbox2, sugestoes2, event))
            campo2.bind("<FocusIn>", lambda event: ATUALIZAR_SUGESTOES(campo2, listbox2, sugestoes2, event))
            campo2.bind("<FocusOut>", lambda event: OCULTAR_LISTA(campo2, listbox2, event))
            campo2.bind("<Down>", lambda event: MOVER_SELECAO(campo2, listbox2, event))
            campo2.bind("<Up>", lambda event: MOVER_SELECAO(campo2, listbox2, event))
            campo2.bind("<Return>", lambda event: MOVER_SELECAO(campo2, listbox2, event))
            listbox2 = tk.Listbox(frameDados, width=45, height=5)
            listbox2.bind("<ButtonRelease-1>", lambda event: SELECIONAR_SUGESTAO(campo2, listbox2, event))
        if "codigo" in nome:
            sugestoes3 = OBTER_CODIGO_EVENTO()
            sugestoes3 = [item[0] for item in sugestoes3]
            campo3 = entradas[nome]
            campo3.bind("<KeyRelease>", lambda event: ATUALIZAR_SUGESTOES(campo3, listbox3, sugestoes3, event))
            campo3.bind("<FocusIn>", lambda event: ATUALIZAR_SUGESTOES(campo3, listbox3, sugestoes3, event))
            campo3.bind("<FocusOut>", lambda event: OCULTAR_LISTA(campo3, listbox3, event))
            campo3.bind("<Down>", lambda event: MOVER_SELECAO(campo3, listbox3, event))
            campo3.bind("<Up>", lambda event: MOVER_SELECAO(campo3, listbox3, event))
            campo3.bind("<Return>", lambda event: MOVER_SELECAO(campo3, listbox3, event))
            listbox3 = tk.Listbox(frameDados, width=45, height=5)
            listbox3.bind("<ButtonRelease-1>", lambda event: SELECIONAR_SUGESTAO(campo3, listbox3, event))

    if tabela == "config":
        barraLateralConfig = CTkFrame(frameDados,fg_color="#2B2B2B",height=800,width=200,border_color="gray",border_width=1)
        barraLateralConfig.pack(side="left")
        barraLateralConfig.pack_propagate(False)
        barraLateralConfig.grid_propagate(False)
        btnConta = CTkButton(barraLateralConfig, text="Minha Conta",command=lambda:EDITAR_CONTAR() ,width=190, height=45, corner_radius=4,fg_color="#2B2B2B", text_color="white",font=("Helvetica", 16,"bold"), hover_color="#808080")
        btnConta.grid(row=0, column=0,pady=5,padx=5)
        if nivelDeAcesso == 2:
            btnGerenciar = CTkButton(barraLateralConfig,text="Gerenciar",command=lambda:PAINEL_ADMINISTRADOR(),width=190, height=45, corner_radius=4,fg_color="#2B2B2B", text_color="white",font=("Helvetica", 16,"bold"), hover_color="#808080")
            btnGerenciar.grid(row=1, column=0,pady=5,padx=5)
        btnOptions =  CTkButton(barraLateralConfig, text="Opções",command=lambda:(VOLTAR(*widgetsAtivos)), width=190, height=45, corner_radius=4,fg_color="#2B2B2B", text_color="white",font=("Helvetica", 16,"bold"), hover_color="#808080")
        btnOptions.grid(row=2, column=0,pady=5,padx=5)
        BOTOES_CONFIRMACAO(frameDados,"config",None,None,None,None,codinomeAtual)

    for i in range(len(campos) - 1):
        atual = entradas[campos[i]]
        proximo = entradas[campos[i + 1]]
        atual.bind("<Return>", lambda e, next_widget=proximo: next_widget.focus())
    entradas[campos[-1]].bind("<Return>", lambda e: entradas[campos[-1]].master.focus())








def BOTOES_SALVAR(frameDados,vez=None,btn=None,btn1=None):
    if vez == None:
        try:
            btn.destroy()
        except:
            pass
        btnSalvar = CTkButton(frameDados, text="Salvar", width=100, height=40,command=lambda: BOTOES_SALVAR(frameDados, "primeira",None,btnSalvar),text_color="white",font = ("Helvetica", 14, "bold"),fg_color = "#2B2B2B", hover_color = "#3CB371", border_width = 2, border_color = "green")
        btnSalvar.place(x=1440, y=865)

    elif vez == "primeira":
        try:
            btn1.destroy()
        except:
            pass
        #fg_color = "#2B2B2B",
        #text_color = "white",
        #font = ("Helvetica", 14, "bold"), hover_color = "#CD5C5C", border_width = 2, border_color = "#B22222")
        btnConfirmar = CTkButton(frameDados, text="Confirmar", width=100, height=40,
                              command=lambda: SALVAR_RELACOES(),text_color="white",font = ("Helvetica", 14, "bold"),fg_color = "#2B2B2B", hover_color = "#3CB371", border_width = 2, border_color = "green")
        btnCancelar = CTkButton(frameDados, text="Cancelar", width=100, height=40,
                                command=lambda: BOTOES_SALVAR(frameDados,None,btnCancelar),text_color="white",font = ("Helvetica", 14, "bold"),fg_color = "#2B2B2B", hover_color = "#CD5C5C", border_width = 2, border_color = "#B22222")
        btnConfirmar.place(x=1440, y=865)
        btnCancelar.place(x=1300, y=865)

def coletar_dados_da_tabela():
    lista_de_dicionarios = []
    colunas = ("Qtde", "Código Evento", "Items", "Complemento", "Referencial", "Valor","SubTotal")

    for item in tabela_itens.get_children():
        valores = tabela_itens.item(item, "values")
        if valores:
            dicionario = {coluna: valor for coluna, valor in zip(colunas, valores)}
            try:
                qtde = int(dicionario["Qtde"])
                valor = float(dicionario["Valor"])
                subtotal = qtde * valor
            except (ValueError, KeyError):
                subtotal = 0.0

            dicionario["SubTotal"] = round(subtotal, 2)
            lista_de_dicionarios.append(dicionario)
    return lista_de_dicionarios

def converter_data_para_mysql(data_br):
    try:
        dia, mes, ano = data_br.strip().split('/')
        return f"{ano}-{mes.zfill(2)}-{dia.zfill(2)}"
    except ValueError:
        return None

def SALVAR_RELACOES():
    global valorTotal,apelidoValido
    PEGAR_DADOS(entradas)
    print(VERIFICAR_DADOS(entradas,camposRelacao))
    skibidi=0
    if VERIFICAR_DADOS(entradas,camposRelacao) and apelidoValido:
        ABRIR_BANCO()
        cursor.execute(f"SELECT * FROM NOTAS_DESPESAS WHERE APELIDO = {dadosEntrada["apelido*Txt(n){D}[50]"]}")
        r = cursor.fetchall()
        notaCliente = 1
        if not r:
            print("dado vazio")
        else:
            ABRIR_BANCO()
            cursor.execute(f"SELECT NºNotaCliente FROM NOTAS_DESPESAS WHERE APELIDO = {dadosEntrada["apelido*Txt(n){D}[50]"]}")
            r = cursor.fetchall()
            r = r[-1][0]
            notaCliente = r + 1
        camposNotaDespesa = {
            "NºNotaCliente": notaCliente, "Apelido": dadosEntrada["apelido*Txt(n){D}[50]"],
            "Emissao": dadosEntrada["emissao*Txt(d){E}[10]"], "Vencimento": dadosEntrada["vencimento*Txt(d){D}[10]"],
            "Periodicidade": dadosEntrada["periodicidade_De_Controle*Txt(a){E}[1]"],
            "Observacao": dadosEntrada["observacaotxt(a){D}[50]"], "TotalDaNota": valorTotal
        }
        ADICIONAR("relacao", "notas_despesas", camposNotaDespesa)

        ABRIR_BANCO()
        cursor.execute(f"SELECT NºNotaGeral FROM NOTAS_DESPESAS ORDER BY NºNotaGeral ASC")
        ultimaNotaGeral = cursor.fetchall()
        ultimaNotaGeral = ultimaNotaGeral[-1][0]
        dadosTabela = coletar_dados_da_tabela()
        listaCamposRelacaoDespesas = []
        for item in dadosTabela:
            camposRelacaoDespesa = {
                "NªNotaGeral":ultimaNotaGeral,"CodigoEvento": item["Código Evento"],
                "QTDE": item["Qtde"], "ITEMS": item["Items"], "Complemento": item["Complemento"],
                "Referencia": item["Referencial"],
                "Valor": item["Valor"], "SubTotal": item["SubTotal"]
            }

            listaCamposRelacaoDespesas.append(camposRelacaoDespesa)
        for i in listaCamposRelacaoDespesas:
            ADICIONAR("relacao", "relacao_despesas", i)
        messagebox.showinfo("Aviso","Dados inseridos com sucesso")
        VOLTAR(frameDados)
        valorTotal = 0.0
        FRAME_DADOS("relacao", camposRelacao)

    else:
        messagebox.showerror("ATENÇÃO","Verifique erros ou se preencheu todos os dados")

def FRAME_DADOS(tabela,campos=None,itemTxt=None,evento=None,codigoEvento=None):
    global frameComScroll,frameComScroll2,clientetxt, numeroTxt, enderecoTxt, complementoTxt, baiiroTxt, distritoTxt, cidadeTxt, UFTxt, CEPTxt, foneRespTxt, CNPJTxt, CPFTxt, CEITxt, IETxt, frameDados, btnAlterar, btnExcluir,entradas,btnAdicionar,btnCancelar
    if opcoesEventoVisiveis == True:
        OPCOES_EVENTO()
    LIMPAR_FRAMES()
    try:
        frameDados.destroy()
    except:
        pass
    if tabela!="relacao":
        frameDados = CTkFrame(janela, width=800, height=600,border_width=2, border_color="gray")
        frameDados.place(x=560, y=100)
    else:
        if opcoesEventoVisiveis == True:
            OPCOES_EVENTO()
        try:
            if frameComScroll is not None:
                frameComScroll.place_forget()
        except:
            pass
        try:
            if frameComScroll2 is not None:
                frameComScroll2.place_forget()
        except:
            pass
        frameDados = CTkFrame(janela, width=1600, height=1000)
        frameDados.place(x=250, y=20)
    frameDados.pack_propagate(False)
    frameDados.grid_propagate(False)

    frameDados.grid_columnconfigure(0, weight=1)
    frameDados.grid_columnconfigure(1, weight=1)
    framesAtivos.append(frameDados)
    CRIAR_WIDGETS(campos,tabela)
    btnVoltar = CTkButton(frameDados,text="VOLTAR",width=50, height=20, corner_radius=18,
                               command=lambda: LIMPAR_FRAMES(itemTxt) if evento == None else VISUALIZAR_EVENTOS(), fg_color="#2B2B2B", text_color="white",
                               font=("Helvetica", 14,"bold"), hover_color="#808080",border_width=2, border_color="gray")

    if tabela !="relacao":
        btnVoltar.place(x=710, y=10)
    else:
        btnVoltar.place(x=1500, y=10)
    if tabela !="relacao" and tabela !="config":
        if (operacao == "buscou"):
            BOTOES_CONFIRMACAO(frameDados, tabela, itemTxt,None,None,campos,codigoEvento)
        else:
            BOTOES_CONFIRMACAO(frameDados, tabela, itemTxt,"adicionar",None,campos)

def RESETAR():
    global entradas,dadosEntrada
    entradas={}
    dadosEntrada={}

def OBTER_APELIDO():
    ABRIR_BANCO()
    consulta = f"SELECT APELIDO FROM CLIENTE"
    cursor.execute(consulta)
    resultados = cursor.fetchall()
    return resultados

def OBTER_NOME(apelido):
    ABRIR_BANCO()
    cursor.execute("SELECT CLIENTE FROM CLIENTE WHERE APELIDO = %s", (apelido,))
    resultados = cursor.fetchall()
    resultados = resultados[0][0]
    return resultados

def VALIDAR_APELIDO(v,sugestoes,label):
    global apelidoValido
    if v == "" or v =="APELIDO":
        return True
    if v in str(sugestoes):
        apelidoValido = True
    else:
        apelidoValido = False

    return len(v)<=10

def OBTER_CNPJ(cnpj):
    global itemTxt
    ABRIR_BANCO()
    cursor.execute("SELECT CPF FROM CLIENTE WHERE CNPJ = %s", (cnpj,))
    resultados = cursor.fetchall()
    resp = True
    if resultados:
        if not itemTxt.get() == resultados[0][0]:
            resp = False
    return resp

def OBTER_CODIGO_EVENTO():
    ABRIR_BANCO()
    consulta = f"SELECT CODIGO FROM EVENTOS"
    cursor.execute(consulta)
    resultados = cursor.fetchall()
    return resultados

def OBTER_DADOS_EVENTO(cod):
    ABRIR_BANCO()
    consulta = f"SELECT * FROM EVENTOS WHERE CODIGO = {cod}"
    cursor.execute(consulta)
    resultados = cursor.fetchall()
    return resultados

def CONSULTAR_BANCO(op, tabela,itemTxt=None,aux=None):
    global bancoVazio, operacao,itemPrimario,cnpjAtual,frame,containerCentral
    bancoVazio = True
    ABRIR_BANCO()
    RESETAR()
    consulta = ""
    camposEntrada = VERIFICAR_TABELA(tabela)
    if VALIDAR_DOCUMENTO(op,itemTxt) or aux == "cc":
        containerCentral.pack_forget()
        print("valido-")
        if op == "busca":
            if tabela != "config" and tabela !="escritorio":
                itemTxt.configure(state="disable")
                itemPrimario = (itemTxt.get())
            if tabela == "cliente":
                consulta = f"""SELECT * FROM cliente WHERE CPF = '{itemPrimario}'"""
            if tabela == "escritorio":
                consulta = f"SELECT * FROM configuracoes_escritorio WHERE CNPJ = '{itemTxt}'"
                print(itemTxt,"att")
            if tabela == "evento":
                consulta = f"SELECT * FROM eventos WHERE codigo = '{itemPrimario}'"
        if op == "busca2":
            if tabela != "config":consulta = f"SELECT * FROM eventos WHERE codigo = '{aux}'"
            else:
                print("chegou enfim")
                consulta = f"SELECT * FROM USUARIOS WHERE REGISTRO = '{codinomeAtual}'"
        cursor.execute(consulta)
        resultados = cursor.fetchall()
        if (resultados):
            if (op == "busca" or op == "busca2"):
                print("aki passando")
                if tabela == "cliente":
                    operacao = "buscou"
                    dados = resultados[0]
                    FRAME_DADOS(tabela,camposEntrada,itemTxt)
                    indices = [1, 9, 2, 5, 7, 8, 7, 3, 4, 10, 11, 13, 14]
                    for nome, i in zip(camposEntrada, indices):
                        entradas[nome].insert(0, dados[i])
                if tabela == "escritorio":
                    operacao = "buscou"
                    dados = resultados[0]
                    FRAME_DADOS(tabela, camposEntrada, itemTxt)
                    indices = [1, 6, 3, 4, 5, 2, 7, 8, 9,0]
                    print("DADOS --",dados)
                    for nome, i in zip(camposEntrada, indices):
                        entradas[nome].insert(0, dados[i])
                if tabela == "config":
                    print("passou aki?")
                    try:
                        frame.destroy()
                    except:
                        pass
                    operacao = "buscou"
                    dados = resultados[0]
                    print("DADOS",dados)
                    FRAME_DADOS(tabela, camposConfig, None)
                    indices = [1,0,2]
                    for nome, i in zip(camposConfig, indices):
                        entradas[nome].insert(0, dados[i])
                if tabela == "evento":
                    operacao = "buscou"
                    dados = resultados[0]
                    FRAME_DADOS(tabela,camposEntrada,itemTxt, "editarEvento" if op=="busca2" else None,resultados[0][0])
                    indices = [1, 2, 3, 4, 5]
                    for nome, i in zip(camposEntrada, indices):
                        if "(v)" not in nome:
                            entradas[nome].insert(0, dados[i])
                        else:
                            entradas[nome].insert(0, str(dados[i]).replace(".",","))
        else:
            operacao = "novo"
            print("100dados")
            if (op == "busca"):
                FRAME_DADOS(tabela,camposEntrada,itemTxt)

        cursor.close()
        conexao.close()
    else:
        messagebox.showerror("ATENÇÃO", f"{VERIFICAR_TABELA2(tabela)} INSERIDO É INVÁLIDO")

def BOTOES_CONFIRMACAO(frameherdado,tabela,itemTxt,verificador= None,operacao= None,campos=None,codigoEvento=None):
    global btnAlterar,btnExcluir,btnConfirmar,btnCancelar
    x = y = 0
    if tabela == "cliente":
        x = 400
        y = 525
    elif tabela == "escritorio" or tabela=="config":
        x = 400
        y = 365
    elif tabela == "evento":
        x = 30
        y = 365
    if verificador == None:
        btnAlterar = CTkButton(frameherdado, text="ALTERAR", width=100, height=50, corner_radius=12,
                               command=lambda: BOTOES_CONFIRMACAO(frameherdado,tabela,itemTxt,"update","codigoEvento",None,codigoEvento), fg_color="#2B2B2B",
                               text_color="white",
                               font=("Helvetica", 14,"bold"), hover_color="#B8860B",border_width=2, border_color="#FFD700")
        btnAlterar.place(x=x,y=y)
        btnExcluir = CTkButton(frameherdado, text="EXCLUIR", width=100, height=50, corner_radius=12,
                               command=lambda: BOTOES_CONFIRMACAO(frameherdado,tabela,itemTxt,"delete",None,None,codigoEvento), fg_color="#2B2B2B",
                               text_color="white",
                               font=("Helvetica", 14,"bold"), hover_color="#CD5C5C",border_width=2, border_color="#B22222")
        btnExcluir.place(x=x+130,y=y)
        widgetsAtivos.append(btnAlterar)
        widgetsAtivos.append(btnExcluir)
    elif verificador =="adicionar":
        btnAdicionar = CTkButton(frameherdado, text="ADICIONAR", width=100, height=50, corner_radius=12,
                                 command=lambda: BOTOES_CONFIRMACAO(frameherdado, tabela, itemTxt, "create",
                                                                    verificador,None,codigoEvento),
                                 fg_color="#2B2B2B",
                                 text_color="white",
                                 font=("Helvetica", 14,"bold"), hover_color="#3CB371",border_width=2, border_color="green")
        btnAdicionar.place(x=x,y=y)
    elif verificador == "update" or verificador =="delete" or verificador=="create" :
       try:
           btnAlterar.destroy()
           btnExcluir.destroy()
       except:
           pass
       DESABILITAR(entradas)
       btnConfirmar = CTkButton(frameherdado, text="CONFIRMAR", width=100, height=50, corner_radius=12,
                              command=lambda: BOTOES_CONFIRMACAO(frameherdado, tabela, itemTxt, "confirmar",verificador,None,codigoEvento),
                              fg_color="#2B2B2B",
                              text_color="white",
                              font=("Helvetica", 14,"bold"), hover_color="#3CB371",border_width=2, border_color="green")
       btnConfirmar.place(x=x,y=y)
       btnCancelar = CTkButton(frameherdado, text="CANCELAR", width=100, height=50, corner_radius=12,
                              command=lambda: BOTOES_CONFIRMACAO(frameherdado, tabela, itemTxt, "cancelar",verificador),
                              fg_color="#2B2B2B",
                              text_color="white",
                              font=("Helvetica", 14,"bold"), hover_color="#CD5C5C",border_width=2, border_color="#B22222")
       btnCancelar.place(x=x+130,y=y)

       labelInfo = CTkLabel(frameherdado,text="Cancele para poder modificar")
       labelInfo.place(x=x,y=y+50)
    elif verificador == "confirmar":
        CONFIRMAR_OPERCACAO(operacao,tabela, itemTxt,codigoEvento)
    elif verificador=="cancelar":
        HABILITAR(entradas)
        try:
            btnConfirmar.destroy()
            btnCancelar.destroy()
        except:
            pass
        if operacao=="create":
            BOTOES_CONFIRMACAO(frameDados, tabela, itemTxt,"adicionar")
        else:
            BOTOES_CONFIRMACAO(frameDados, tabela, itemTxt)


def VERIFICAR_TABELA2(evento):
    nometabela=evento
    return nometabela
def LIMPAR_FRAMES(config = None):
    global frameComScroll,frameComScroll2
    for frame in framesAtivos:
        frame.destroy()
    framesAtivos.clear()
    try:
        if frameComScroll is not None:
            frameComScroll.place_forget()
    except:
        pass
    try:
        if frameComScroll2 is not None:
            frameComScroll2.place_forget()
    except:
        pass
    if config != None and tabelaGeral!="empresa":
        config.configure(state="normal")

def VERIFICAR_TABELA(evento):
    camposEntrada=[]
    if evento == "cliente":
        camposEntrada = camposEntradaCliente
    elif evento == "escritorio" or evento == "config":
        camposEntrada = camposEntradaEscritorio
    elif evento == "evento":
        camposEntrada = camposEvento
    return camposEntrada
def SELECIONAR_OPERACAO(evento,t=None):
    global itemTxt, frame, tabelaGeral,frameBusca,frameComScroll,frameComScroll2,frame
    if opcoesEventoVisiveis == True and evento !="evento":
        OPCOES_EVENTO()
    if opcoesRelacaoVisiveis == True and evento !="evento":
        OPCOES_RELACAO()
    try:
        if frameComScroll is not None:
            frameComScroll.place_forget()
    except:
        pass
    try:
        if frameComScroll2 is not None:
            frameComScroll2.place_forget()
    except:
        pass
    try :
        frame.destroy()
    except:
        pass
    frame = CTkFrame(janela, border_width=2, border_color="gray", height=65, width=400)
    frame.place(x=760,y=5)
    frame.grid_propagate(False)

    texto = ""
    if evento == "cliente":
        texto = "CPF"
        tabelaGeral = "cliente"
    elif evento == "escritorio":
        texto = "CNPJ"
        tabelaGeral = "empresa"
    elif evento == "evento":
        texto = "EVENTO"
        tabelaGeral = "evento"
    elif evento == "relacao":
        texto = "RELACAO"
        tabelaGeral = "relacao"
    itemLabel = CTkLabel(frame, text=texto, text_color="white", font=("Helvetica", 16,"bold"))
    itemLabel.place(x=15,y=20)
    LIMPAR_FRAMES()
    try:
        VOLTAR(btnAdicionar, btnCancelar, frameDados)
    except:
        pass
    itemTxt = CTkEntry(frame, width=190, corner_radius=50, height=45, validate="key", validatecommand=vcmd,
                       placeholder_text=texto,font=("Helvetica", 16))
    itemTxt.place(x=90,y=10)
    itemTxt.bind("<KeyRelease>", lambda event:FORMATAR_DOCUMENTO(event,itemTxt,evento))
    itemTxt.bind("<KeyPress>", lambda event:BLOQUEAR_CARACTERES(event,itemTxt))
    itemTxt.bind("<Return>", lambda event: CONSULTAR_BANCO("busca", evento,itemTxt))
    widgetsAtivos.append(frame)
    print("appendou",widgetsAtivos)
    btnBuscar = CTkButton(frame, text="BUSCAR", width=100, height=40, corner_radius=7,
                          command=lambda: CONSULTAR_BANCO("busca", evento,itemTxt),
                          fg_color="#2B2B2B", text_color="white", font=("Helvetica", 14,"bold"), hover_color="#808080",border_width=2, border_color="gray")
    #btnBuscar.grid(row=0, column=4, pady=10, padx=5)
    btnBuscar.place(x=290,y=11)

    #framesAtivos.append(frame)

janela = CTk()
janela.geometry("1920x1080")
largura = janela.winfo_screenwidth()
altura = janela.winfo_screenheight()
janela.geometry(f"{largura}x{altura}+0+0")

vcmd = (janela.register(VALIDAR_ENTRADA), "%P")

barraLateral = CTkFrame(janela,width=204,height=1080,border_color="gray",border_width=2)
barraLateral.grid_propagate(False)
barraLateral.grid_columnconfigure(0, weight=1)
barraLateral.grid_rowconfigure(8, weight=1)

def CRIAR_CONTAINER():
    global containerCentral
    containerCentral = CTkFrame(janela, width=325, height=350, border_width=2, border_color="white")
    containerCentral.pack_propagate(False)
    containerCentral.pack(expand=True, anchor="center")

def DADOS_CRIACAO_USUARIO(container,l):
    global containerCentral,dados
    codinome = CTkEntry(container, placeholder_text="Codinome ")
    senha = CTkEntry(container,placeholder_text="Senha")
    codinome.pack(pady=3)
    if l == False:
        nome = CTkEntry(container, placeholder_text="Nome")
        nome.pack(pady=3)
        dados = [codinome, nome, senha]
    else:
        dados = [codinome, senha]
    senha.pack(pady=3)
    return dados

def CADASTRAR_USUARIO(dados):
    global nivelDeAcesso
    if not COMANDO_NO_BANCO(f"SELECT * FROM USUARIOS WHERE REGISTRO = '{dados[1]}'"):
        COMANDO_NO_BANCO(f"INSERT INTO USUARIOS (nome,registro, senha, nivelDeAcesso) VALUES ('{dados[0]}', '{dados[1]}', '{dados[2]}','{nivelDeAcesso}')")
        LOGAR_USUARIO([dados[1], dados[2]])
    else:
        print("Esse codinome já esta em uso")

def MOSTRAR_MENSAGEM(mensagem, tempo=2000, fadeout=50):
    largura = 200
    altura = 75
    tela_largura = 1920
    tela_altura = 1080
    x = (tela_largura // 2) - (largura // 2)
    offset = 450
    y = (tela_altura // 2) - (altura // 2) + offset

    popup = CTkToplevel(fg_color="#66CDAA")
    popup.geometry(f"{largura}x{altura}+{x}+{y}")

    popup.overrideredirect(True)
    popup.attributes("-topmost", True)
    popup.attributes("-alpha", 1.0)

    label = CTkLabel(
        popup, text=mensagem,
        text_color="white",
        font=("Helvetica", 16,"bold")
    )
    label.pack(expand=True, fill="both", padx=10, pady=10)
    popup.after(tempo, lambda: DESAPARECER(popup, fadeout))

def DESAPARECER(janela, fadeout):
    alpha = janela.attributes("-alpha")
    if alpha > 0:
        alpha -= 0.05   # velocidade do fade (quanto menor, mais suave)
        janela.attributes("-alpha", alpha)
        janela.after(fadeout, lambda: DESAPARECER(janela, fadeout))
    else:
        janela.destroy()

def LOGAR_USUARIO(dados):
    global codinomeAtual,nivelDeAcesso
    registro = dados[0]
    senha = dados[1]
    resultado = COMANDO_NO_BANCO(f"SELECT SENHA FROM USUARIOS WHERE REGISTRO = '{registro}'")
    if resultado:
        if resultado[0][0] == senha:
            codinomeAtual = registro
            MOSTRAR_MENSAGEM("Login Realizado", 800, 20)
            print("Senha correta. Logado!")
            nivelDeAcesso = COMANDO_NO_BANCO(f"SELECT NIVELDEACESSO FROM USUARIOS WHERE REGISTRO = '{registro}'")[0][0]
            barraLateral.place(x=-2, y=-3)
            if nivelDeAcesso == 1:
                try:btnCliente.grid_forget()
                except:pass
                try: btnEvento.grid_forget()
                except:pass
                try:btnEmpresa.grid_forget()
                except:pass
            else:
                try:btnCliente.grid(row=0,column=0,pady=5)
                except:pass
                try: btnEvento.grid(row=1,column=0,pady=5)
                except:pass
                try: btnEmpresa.grid(row=7, column=0, pady=5)
                except:pass
            containerCentral.pack_forget()
            #containerCentral.destroy()
        else:
            print("Senha incorreta")
    else:
        print("Login não existe")

def ENVIAR_DADOS_LOGIN(*componentes, valv):
    d = [c.get() for c in componentes]
    print(d,valv)
    if valv == False:
        CADASTRAR_USUARIO(d)

    else:
        LOGAR_USUARIO(d)

def MODULO():
    global containerCentral,nivelDeAcesso
    valv = False
    CRIAR_CONTAINER()
    tabview = CTkTabview(containerCentral, width=100, height=100,fg_color="#2B2B2B",segmented_button_selected_color="#1f1f1f",
    segmented_button_selected_hover_color="#808080",
    segmented_button_unselected_hover_color="#1f1f1f"
                         ,text_color="white")
    tabview._segmented_button.configure(font=("Helvetica", 16, "bold"))
    tabview.pack(expand=True)
    tabview.add("Cadastro")
    tabview.add("Login")
    abaCadastro = tabview.tab("Cadastro")
    abaLogin = tabview.tab("Login")

    if not COMANDO_NO_BANCO("SELECT * FROM USUARIOS"):
        nivelDeAcesso = 2
        valv = False
        infoTxt = CTkLabel(abaCadastro, text="Insira os dados para cadastrar o \nprimeiro usuário(ADMINISTRADOR)",width=250,height=35,corner_radius=12,font=("Helvetica", 16, "bold"),text_color="white")
        infoTxt.pack(pady=5)
    else:
        nivelDeAcesso = 1
        valv = False

    nome = CTkEntry(abaCadastro, placeholder_text="Nome", width=250, height=35, corner_radius=12)
    codinome = CTkEntry(abaCadastro, placeholder_text="Codinome", width=250, height=35, corner_radius=12)
    senha = CTkEntry(abaCadastro, placeholder_text="Senha", width=250, height=35, corner_radius=12)
    nome.bind("<KeyPress>", lambda event: BLOQUEAR_CARACTERES(event,nome,"(A)"))
    codinome.bind("<KeyPress>", lambda event: BLOQUEAR_CARACTERES(event, nome, "(a)"))
    senha.bind("<KeyPress>", lambda event: BLOQUEAR_CARACTERES(event, nome, "(a)"))
    nome.pack(pady=3)
    codinome.pack(pady=3)
    senha.pack(pady=3)
    dadosCadastro = [nome, codinome, senha]
    btn_cadastrar = CTkButton(abaCadastro, text="Confirmar Cadastro",
                              command=lambda: ENVIAR_DADOS_LOGIN(*dadosCadastro, valv=False), hover_color="#808080",
                              fg_color="#2B2B2B", border_color="white", border_width=1, font=("Helvetica", 16, "bold"))
    btn_cadastrar.pack(pady=10)

    if COMANDO_NO_BANCO("SELECT * FROM USUARIOS"):
        valv = True
        codinome_login = CTkEntry(abaLogin, placeholder_text="Codinome",width=250,height=35,corner_radius=12)
        codinome.bind("<KeyPress>", lambda event: BLOQUEAR_CARACTERES(event, nome, "(a)"))
        senha.bind("<KeyPress>", lambda event: BLOQUEAR_CARACTERES(event, nome, "(a)"))
        senha_login = CTkEntry(abaLogin, placeholder_text="Senha",width=250,height=35,corner_radius=12)
        codinome_login.pack(pady=3)
        senha_login.pack(pady=3)
        dadosLogin = [codinome_login, senha_login]

        btn_login = CTkButton(abaLogin, text="Entrar",
                              command=lambda: ENVIAR_DADOS_LOGIN(*dadosLogin, valv=True),hover_color="#808080",fg_color="#2B2B2B",border_color="white",border_width=1,font=("Helvetica", 16, "bold"))
        btn_login.pack(pady=10)
    else:
        CTkLabel(abaLogin, text="Cadastre o primeiro usuário \npara ativar o login",font=("Helvetica", 16, "bold"),text_color="white").pack(pady=20)

def EMPRESA():
    global cnpjAtual
    if not COMANDO_NO_BANCO("SELECT * FROM CONFIGURACOES_ESCRITORIO"):
        FRAME_DADOS("escritorio",camposEntradaEscritorio)
        print("nada aqui né")
    else:
        print("CNPJ---",COMANDO_NO_BANCO("SELECT CNPJ FROM CONFIGURACOES_ESCRITORIO")[0][0])
        cnpjAtual = COMANDO_NO_BANCO("SELECT CNPJ FROM CONFIGURACOES_ESCRITORIO")[0][0]
        CONSULTAR_BANCO("busca", "escritorio", COMANDO_NO_BANCO("SELECT CNPJ FROM CONFIGURACOES_ESCRITORIO")[0][0],"cc")
MODULO()
#LOGAR_USUARIO(["lio","123"])



#textoCNPJ = CTkLabel(containerCentral, text="Entre com o CNPJ",text_color="white", font=("Helvetica", 16))
#textoCNPJ.pack(pady=10)

tabelaGeral = "empresa"
#cnpjEntry = CTkEntry(containerCentral,width=190, height=40,corner_radius=50,validate="key", validatecommand=vcmd)
#cnpjEntry.pack(pady=15)
#btnConfirmar = CTkButton(containerCentral, text="CONFIRMAR", width=100, height=30, corner_radius=50,command=lambda: (CONSULTAR_BANCO("busca", "escritorio",cnpjEntry)),
                         # fg_color="#2B2B2B", text_color="white", font=("Helvetica", 14,"bold"), hover_color="#808080",border_width=2, border_color="gray")
#btnConfirmar.pack(pady=20)

#cnpjEntry.bind("<KeyRelease>", lambda event:FORMATAR_DOCUMENTO(event,cnpjEntry,"escritorio"))
#cnpjEntry.bind("<KeyPress>", lambda event:BLOQUEAR_CARACTERES(event,cnpjEntry))
#cnpjEntry.bind("<Return>", lambda event: CONSULTAR_BANCO("busca", "escritorio",cnpjEntry))






opcoesEventoVisiveis = False

ultimoSub = None
def WIDGET_SELECIONADO(componente):
    global ultimoComponenteSelecionado,ultimoSub
    if componente.winfo_height() == 45:
        if ultimoComponenteSelecionado and ultimoComponenteSelecionado != componente:
            ultimoComponenteSelecionado.configure(fg_color="#2B2B2B", border_color="#2B2B2B", border_width=0)
            #ultimoComponenteSelecionado.configure(state="enabled")
        if ultimoComponenteSelecionado == componente:
            componente.configure(fg_color="#2B2B2B", border_color="#2B2B2B", border_width=0)
            #ultimoComponenteSelecionado.configure(state="enabled")
            ultimoComponenteSelecionado = None
            print("igual")
        else:
            componente.configure(fg_color="#1f1f1f", border_color="white", border_width=1)
            #componente.configure(state="disabled")

            ultimoComponenteSelecionado = componente
            try:
                ultimoSub.configure(text=ultimoSub.cget("text").replace("<", "").replace(">", ""),border_width=0)
            except:
                pass
            ultimoSub = None
            print("diferente")
    else:
        if ultimoSub and ultimoSub != componente:
            ultimoSub.configure( border_width=0,text=ultimoSub.cget("text").replace("<","").replace(">",""))
        if ultimoSub == componente:
            componente.configure(  border_width=0)
            ultimoSub = None
            componente.configure(text=componente.cget("text").replace("<","").replace(">",""))
            print("sub - desselecionado")
        else:
            texto = "< "+componente.cget("text")+" >"
            componente.configure(border_color="white", border_width=1,text=texto)

            ultimoSub = componente
            print("sub - selecionado")



def OPCOES_EVENTO():
    global opcoesEventoVisiveis,opcoesRelacaoVisiveis
    WIDGET_SELECIONADO(btnEvento)
    if opcoesEventoVisiveis:
        sub_evento1.grid_forget()
        sub_evento2.grid_forget()
        opcoesEventoVisiveis = False

    else:
        sub_evento1.grid(row=2,column=0,pady=0,padx=0)
        sub_evento2.grid(row=3,column=0,pady=0,padx=0)

        try:
            sub_relacao1.grid_forget()
            sub_relacao2.grid_forget()
            #btnRelacao.configure(fg_color="#2B2B2B",border_color="#2B2B2B")
            opcoesRelacaoVisiveis = False
        except:
            pass

        opcoesEventoVisiveis = True

def OBTER_EVENTOS():
    ABRIR_BANCO()
    cursor.execute("SELECT * FROM EVENTOS")
    resultados = cursor.fetchall()
    return resultados


def FORMATAR_VALOR(valor):
    try:
        valor_float = float(valor)
        return f"{valor_float:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except ValueError:
        return valor

def VISUALIZAR_EVENTOS():
    global frame,frameBusca,frameComScroll,frameComScroll2
    LIMPAR_FRAMES()
    try:
        print("aki entrou")
        frameComScroll2.place_forget()
    except:
        print("mas saiu")
        pass
    try:
        frame.destroy()
    except:
        pass
    frameBusca = CTkFrame(janela,width=800)
    frameBusca.place(x=660,y=20)
    entradaBusca = CTkEntry(frameBusca, placeholder_text="Digite o termo da busca...", width=300,height=50)
    entradaBusca.pack(side="left", padx=5, pady=5, fill="x", expand=True)
    menuFiltro = CTkOptionMenu(frameBusca, values=["Todos", "Código", "Descrição", "Complemento", "Referência", "Valor"],height=50,fg_color="#4a4a4a", text_color="white",font=("Helvetica", 14,"bold"),button_color="#2B2B2B",
                     button_hover_color="#808080")
    menuFiltro.set("Todos")
    menuFiltro.pack(side="left", padx=5)
    btnBuscar = CTkButton(frameBusca, text="Buscar", command=lambda:BUSCAR_EVENTOS(entradaBusca,menuFiltro,OBTER_EVENTOS(),frameComScroll),height=50,fg_color="#2B2B2B", text_color="white",
                                         font=("Helvetica", 14,"bold"), hover_color="#808080",border_width=2, border_color="gray")
    btnBuscar.pack(side="left", padx=5)
    frameComScroll = CTkScrollableFrame(janela, width=870, height=600)
    framesAtivos.append(frameBusca)
    framesAtivos.append(frameComScroll)
    frameComScroll.place(x=480,y=100)
    exibirEventos(OBTER_EVENTOS(),frameComScroll)




def exibirEventos(lista_eventos,frameComScroll):
    for widget in frameComScroll.winfo_children():
        widget.destroy()
    print(lista_eventos)
    if lista_eventos !=[]:
        for evento in lista_eventos:
            eventoCodigo, descricao, complemento, referencia, valor = evento
            evento_frame = CTkFrame(frameComScroll, corner_radius=10, border_color="white", border_width=1)
            evento_frame.pack(padx=5, pady=5, fill="x")
            texto = f"""
Código: {eventoCodigo}
Descrição: {descricao}
Complemento: {complemento}
Referência: {referencia}
Valor: R$ {FORMATAR_VALOR(valor)}
            """
            label = CTkLabel(evento_frame, text=texto.strip(), anchor="w", justify="left", font=("Helvetica", 20))
            label.pack(padx=10, pady=10, anchor="w")
            btnEditar = CTkButton(evento_frame, text="Editar", width=100, height=25,command= lambda c=eventoCodigo:EDITAR_EVENTO(c),
                                  fg_color="#2B2B2B",text_color="white",border_color="gray",border_width=2,hover_color="#808080")
            btnEditar.pack(padx=10, pady=5, anchor="e")

    else:
        label = CTkLabel(frameComScroll, text="Sem Dados", font=("Helvetica", 20))
        label.pack(padx=10, pady=10, fill="x")

def EDITAR_EVENTO(codigoEvento):
    CONSULTAR_BANCO("busca2", "evento", None,codigoEvento)

def BUSCAR_EVENTOS(entradaBusca,menuFiltro,eventos,frameComScroll):
    termo = entradaBusca.get().lower().strip()
    filtro = menuFiltro.get()
    if termo == "":
        exibirEventos(eventos,frameComScroll)
        return
    filtrados = []
    for evento in eventos:
        id_str = str(evento[0]).lower()
        descricao = evento[1].lower()
        complemento = evento[2].lower()
        referencia = evento[3].lower()
        valor_str = str(evento[4]).lower()
        if filtro == "Todos":
            if (
                    termo in id_str or termo in descricao or termo in complemento or termo in referencia or termo in valor_str):
                filtrados.append(evento)
        elif filtro == "Código" and termo in id_str:
            filtrados.append(evento)
        elif filtro == "Descrição" and termo in descricao:
            filtrados.append(evento)
        elif filtro == "Complemento" and termo in complemento:
            filtrados.append(evento)
        elif filtro == "Referência" and termo in referencia:
            filtrados.append(evento)
        elif filtro == "Valor" and termo in valor_str:
            filtrados.append(evento)


    exibirEventos(filtrados,frameComScroll)
    frameComScroll._parent_canvas.yview_moveto(0)


btnCliente = CTkButton(barraLateral, text="CLIENTE", command=lambda : (SELECIONAR_OPERACAO("cliente"),WIDGET_SELECIONADO(btnCliente)),width=200, height=45, corner_radius=4,
                       fg_color="#2B2B2B", text_color="white",font=("Helvetica", 16,"bold"), hover_color="#808080")
btnCliente.grid(row=0,column=0,pady=5)

btnEvento = CTkButton(barraLateral, text="EVENTO",command=lambda:  (LIMPAR_FRAMES() ,OPCOES_EVENTO(),VOLTAR(*widgetsAtivos)), width=200, height=45, corner_radius=4, fg_color="#2B2B2B",
                      text_color="white",font=("Helvetica", 16,"bold"), hover_color="#808080")
sub_evento1 = CTkButton(barraLateral, text="ADICIONAR",command=lambda : (SELECIONAR_OPERACAO("evento"),WIDGET_SELECIONADO(sub_evento1)), height=40,width=200,corner_radius=4, fg_color="#1f1f1f",
                        hover_color="#808080",text_color="white",font=("Helvetica", 14,"bold"))
sub_evento2 = CTkButton(barraLateral, text="VISUALIZAR",command=lambda : (VISUALIZAR_EVENTOS(),WIDGET_SELECIONADO(sub_evento2)),height=40,width=200 ,corner_radius=4, fg_color="#1f1f1f",
                        hover_color="#808080",text_color="white",font=("Helvetica", 14,"bold"),)
btnEvento.grid(row=1,column=0,pady=5)

btnEmpresa = CTkButton(barraLateral, text="EMPRESA", command=lambda : (SELECIONAR_OPERACAO(None),VOLTAR(*widgetsAtivos),EMPRESA(),WIDGET_SELECIONADO(btnEmpresa)),width=200, height=45, corner_radius=4,
                       fg_color="#2B2B2B", text_color="white",font=("Helvetica", 16,"bold"), hover_color="#808080")
btnEmpresa.grid(row=7,column=0,pady=5)
opcoesRelacaoVisiveis = False

def OPCOES_RELACAO():
    global opcoesRelacaoVisiveis,opcoesEventoVisiveis,btnEvento
    WIDGET_SELECIONADO(btnRelacao)
    if opcoesRelacaoVisiveis:
        sub_relacao1.grid_forget()
        sub_relacao2.grid_forget()
        opcoesRelacaoVisiveis = False

    else:
        sub_relacao1.grid(row=5,column=0,pady=0,padx=0)
        sub_relacao2.grid(row=6,column=0,pady=0,padx=0)
        #btnRelacao.configure(fg_color="#1f1f1f",border_color="white",border_width=1)
        try:
            sub_evento1.grid_forget()
            sub_evento2.grid_forget()
            #btnEvento.configure(fg_color="#2B2B2B",border_color="#2B2B2B")
            opcoesEventoVisiveis = False
        except:
            pass
        opcoesRelacaoVisiveis = True

def OBTER_NOTA():
    ABRIR_BANCO()
    cursor.execute(f"SELECT * FROM NOTAS_DESPESAS")
    resultados = cursor.fetchall()
    return  resultados

def formatar_data_brasil(data_iso):
    try:
        ano, mes, dia = data_iso.split('-')
        return f"{dia}/{mes}/{ano}"
    except ValueError:
        return "Formato de data inválido"

def VISUALIZAR_NOTAS():
    global frame,frameBusca2,frameComScroll2,frameComScroll
    LIMPAR_FRAMES()
    try:
        frameComScroll.place_forget()
    except:
        pass
    try:
        frame.destroy()
    except:
        pass
    frameBusca2 = CTkFrame(janela,width=800)
    frameBusca2.place(x=660,y=20)
    entradaBusca2 = CTkEntry(frameBusca2, placeholder_text="Digite o termo da busca...", width=300,height=50)
    entradaBusca2.pack(side="left", padx=5, pady=5, fill="x", expand=True)
    menuFiltro2 = CTkOptionMenu(frameBusca2, values=["Todos", "Nome","NºNota Geral", "NºNota Cliente", "Apelido", "Periodicidade", "Total da Nota"],height=50,fg_color="#4a4a4a", text_color="white",font=("Helvetica", 14,"bold"),button_color="#2B2B2B",
                     button_hover_color="#808080")
    menuFiltro2.set("Todos")
    menuFiltro2.pack(side="left", padx=5)
    btnBuscar2 = CTkButton(frameBusca2, text="Buscar", command=lambda:BUSCAR_NOTAS(entradaBusca2,menuFiltro2,OBTER_NOTA(),frameComScroll2),height=50,fg_color="#2B2B2B", text_color="white",
                                         font=("Helvetica", 14,"bold"), hover_color="#808080",border_width=2, border_color="gray")
    btnBuscar2.pack(side="left", padx=5)

    frameComScroll2 = CTkScrollableFrame(janela, width=870, height=600)
    framesAtivos.append(frameBusca2)
    framesAtivos.append(frameComScroll2)
    frameComScroll2.place(x=480,y=100)
    EXIBIR_NOTAS(OBTER_NOTA(),frameComScroll2)


def EXIBIR_NOTAS(listaNotas, frameComScroll):


    for widget in frameComScroll.winfo_children():
        widget.destroy()

    if listaNotas != []:
        for evento in listaNotas:
            print(listaNotas)
            print(evento)
            notaGeral, notaCliente, apelido, emissao, vencimento, periodicidade, observacao, totalDaNota = evento
            evento_frame = CTkFrame(frameComScroll, corner_radius=10, border_color="white", border_width=1)
            evento_frame.pack(padx=5, pady=5, fill="x")

            texto = f"""
Nome do Cliente: {OBTER_NOME(apelido)}
Número da Nota Geral: {notaGeral}
Número da Nota Cliente: {notaCliente}
Apelido: {apelido}
Emissão: {formatar_data_brasil(str(emissao))}
Vencimento: {formatar_data_brasil(str(vencimento))}
Periodicidade: {periodicidade}
Observação: {observacao}
Total da Nota: R$ {FORMATAR_VALOR(totalDaNota)}
            """

            label = CTkLabel(evento_frame, text=texto.strip(), anchor="w", justify="left", font=("Helvetica", 20))
            label.pack(padx=10, pady=10, fill="x")

            frameDetalhesDaNota = CTkFrame(evento_frame,fg_color="#2B2B2B")
            frameDetalhesDaNota.pack(fill="x", padx=5, pady=5)
            frameDetalhesDaNota.pack_forget()
            btnEmitirNota = CTkButton(
                evento_frame, text="Emitir Nota",
                command=lambda n=notaGeral: (EMITIR_NOTA(n)),
                fg_color="#2B2B2B", text_color="white", border_color="gray", border_width=2, hover_color="#808080"
            )
            btnEmitirNota.pack(padx=10, pady=5, anchor="e")

            btnInspecionar = CTkButton(
                evento_frame,text="INSPECIONAR",command=lambda n=notaGeral,d=frameDetalhesDaNota:OCULTAR_ESPECIFICACOES_DA_NOTA(n,d),
                fg_color="#2B2B2B",text_color="white",border_color="gray",border_width=2,hover_color="#808080"
            )
            btnInspecionar.pack(padx=10, pady=5, anchor="e")

    else:
        label = CTkLabel(frameComScroll, text="Sem Dados", font=("Helvetica", 20))
        label.pack(padx=10, pady=10, fill="x")

def escolher_local_salvamento():
    root = tk.Tk()
    root.withdraw()

    tipos_de_arquivo = [
        ("Arquivos PDF", "*.pdf")
    ]

    # Abre a janela de diálogo "Salvar como..."
    caminho_arquivo = filedialog.asksaveasfilename(
        title="Selecione o local para salvar o PDF",
        defaultextension=".pdf",
        filetypes=tipos_de_arquivo,
        initialdir=os.path.expanduser("~")
    )

    webbrowser.open_new_tab(f"file://{os.path.abspath(caminho_arquivo)}")

    return caminho_arquivo

def EMITIR_NOTA(notaGeral):

    nota = COMANDO_NO_BANCO(f"SELECT * FROM NOTAS_DESPESAS WHERE NºNotageral = {notaGeral}")
    relacoes = COMANDO_NO_BANCO(f"SELECT * FROM RELACAO_DESPESAS WHERE NºNotageral = {notaGeral}")
    dadosCliente = COMANDO_NO_BANCO(f"SELECT *  FROM CLIENTE WHERE APELIDO = {nota[0][2]}")
    dados_cabecalho = {
        'emissao': '11/11/1111',
        'vencimento': '11/11/1111',
        'numero': '1'
    }

    gerar_pdf(nota,relacoes,dadosCliente)

def wrap_text(texto, max_chars):
    linhas = []
    while len(texto) > max_chars:
        linhas.append(texto[:max_chars])
        texto = texto[max_chars:]
    linhas.append(texto)
    return linhas



def gerar_pdf(nota, relcaoes, cliente):

    c = canvas.Canvas(escolher_local_salvamento(), pagesize=A4)
    largura, altura = A4
    y = altura - 30
    contador = COMANDO_NO_BANCO(f"SELECT * FROM CONFIGURACOES_ESCRITORIO")

    cnpj,nome,razaosocial,endereco,bairro,cidade,cep,telefone1,telefone2,contabilista = contador[0]

    def checar_espaco(linhas_necessarias):
        nonlocal y
        if y - (linhas_necessarias * 12) < 50:
            c.showPage()
            y = altura - 30

    # === Bloco 1: Cabeçalho Contador ===
    caixa_top = y
    y -= 60
    c.rect(25, y, 545, caixa_top - y + 10)

    c.line(25, y, 25, y-28)
    c.line(570, y, 570, y-28)
    y = caixa_top - 10
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(largura / 2, y, f"{nome}")
    y -= 12
    c.setFont("Helvetica", 8)
    c.drawCentredString(largura / 2, y, f"Contabilista: {contabilista} - CRC: SEM")
    y -= 10
    c.drawCentredString(largura / 2, y, f"{endereco}, 596 - 1 andar - {bairro}")
    y -= 10
    c.drawCentredString(largura / 2, y, f"Fone: {telefone1} / {telefone2} - {cep} - {cidade} - SP")
    y -= 10
    c.drawCentredString(largura / 2, y, f"CNPJ/CPF: {cnpj} - CRC: 25PJ04109/O-3-SP")
    y -= 15

    # === Bloco 2: Título ===
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(largura / 2, y-10, "NOTA DE DESPESA")
    y -= 20

    # === Bloco 3: Caixa de Datas e Nº Nota ===
    caixa_data_top = y
    y -= 20
    c.rect(25, y, 545, caixa_data_top - y )
    y = caixa_data_top - 10
    notaGeral, notaCliente, apelido, data_emissao, data_vencimento, tipo, observacao, valor_total = nota[0]
    c.setFont("Helvetica", 9)
    c.drawString(30, y-3, f"Emissão: {data_emissao.strftime('%d/%m/%Y')}")
    c.drawCentredString(largura/2, y-3, f"Vencimento: {data_vencimento.strftime('%d/%m/%Y')}")
    c.drawRightString(540, y-3, f"Nº Nota: {notaGeral}")
    y -= 20

    # === Bloco 4: Dados do Cliente ===
    caixa_cliente_top = y
    y -= 70
    c.rect(25, y, 545, caixa_cliente_top - y + 10)
    y = caixa_cliente_top - 10
    (apelido, nome_cliente, endereco, numero, compl, bairro,distrito , cidade, uf, cep, telefone, cnpj, cpf, cei, ie) = cliente[0]
    c.drawString(30, y, f"Cliente: {nome_cliente}")
    c.drawRightString(540, y, f"Apelido: {apelido}")
    y -= 12
    c.drawString(30, y, f"Endereço: {endereco}, {numero} {compl}")
    c.drawRightString(540, y, f"NºNota Cliente: {notaCliente}")
    y -= 12

    c.drawString(30, y, f"Bairro: {bairro}")
    c.drawCentredString(largura/2, y, f"Fone Resp: {telefone}")
    y -= 12
    c.drawString(30, y, f"Cidade: {cidade} / UF: {uf} / CEP: {cep}")
    y -= 12
    c.drawString(30, y, f"CNPJ: {cnpj} / CPF: {cpf}")
    c.drawCentredString(largura / 2, y, f"CEI: {cei}")
    c.drawCentredString(largura / 2 + 40, y, f"IE: {ie}")
    y -= 20

    # === Bloco 5: Itens ===
    caixa_itens_top = y
    altura_inicio_itens = y
    c.setFont("Helvetica-Bold", 9)
    c.drawString(30, y-2, "Qtd")
    c.drawString(70, y-2, "Itens")
    c.drawString(250, y-2, "Complemento")
    c.drawString(400, y-2, "Referência")
    c.drawString(500, y-2, "Valor")
    y -= 12
    c.line(25, y+5, 570, y+5)

    y -= 12
    c.setFont("Helvetica", 9)

    for rel in relcaoes:
        _, _, qtd, evento, complemento, referencia, valor_unitario, valor_item_total = rel
        checar_espaco(3)

        evento_linhas = wrap_text(evento, 25)
        complemento_linhas = wrap_text(complemento, 20)
        referencia_linhas = wrap_text(referencia, 10)
        max_linhas = max(len(evento_linhas), len(complemento_linhas), len(referencia_linhas))

        for i in range(max_linhas):
            if i == 0:
                c.drawString(30, y, str(qtd))
            if i < len(evento_linhas):
                c.drawString(70, y, evento_linhas[i])
            if i < len(complemento_linhas):
                c.drawString(250, y, complemento_linhas[i])
            if i < len(referencia_linhas):
                c.drawString(400, y, referencia_linhas[i])

            if i == 0:
                c.drawRightString(540, y, f"R$ {valor_item_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            y -= 12
        y -= 5

    caixa_itens_bottom = y + 5
    c.rect(25, caixa_itens_bottom+8, 545, altura_inicio_itens - caixa_itens_bottom)

    # === Bloco 6: Total + Observação ===
    y -= 20
    caixa_total_top = y
    y -= 40
    c.rect(25, y+23, 545, caixa_total_top - y + 10)
    c.rect(25, y+23, 545, 30)
    y = caixa_total_top - 10
    c.setFont("Helvetica-Bold", 9)
    c.drawRightString(540, y+30, f"Total: R$ {valor_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

    y -= 15
    c.setFont("Helvetica", 10)
    for linha in wrap_text(f"Observação: {observacao}", 90):
        c.drawString(30, y+25, linha)
        y -= 10

    y -= 10
    c.setFont("Helvetica-Oblique", 7)

    c.save()


def OCULTAR_ESPECIFICACOES_DA_NOTA(notaGeral, frameDetalhesDaNota):
    if frameDetalhesDaNota.winfo_ismapped():
        frameDetalhesDaNota.pack_forget()
    else:
        for widget in frameDetalhesDaNota.winfo_children():
            widget.destroy()
        relacoes = OBTER_RELACOES(notaGeral)
        if relacoes:
            for relacao in relacoes:
                numGeral, codigoEvento, quantidade, descricao, complemento, referencia, valorUnit, total = relacao
                texto_relacao = f"""
___________________________________________________________________________________________________________________

Número da Nota Geral: {numGeral}
Código Evento: {codigoEvento}
Quantidade: {quantidade}
Descrição: {descricao}
Complemento: {complemento}
Referência: {referencia}
Valor Unitário: R$ {FORMATAR_VALOR(valorUnit)}
Sub Total: R$ {FORMATAR_VALOR(total)}
"""
                lbl = CTkLabel(frameDetalhesDaNota, text=texto_relacao.strip(), anchor="w", justify="left",
                               font=("Helvetica", 20))
                lbl.pack(anchor="w", padx=10, pady=5, fill="x")
        frameDetalhesDaNota.pack(fill="x", padx=5, pady=5)

def OBTER_RELACOES(n):
    ABRIR_BANCO()
    cursor.execute(f"SELECT * FROM RELACAO_DESPESAS WHERE NºNotageral = {n}")
    r = cursor.fetchall()
    return r

def BUSCAR_NOTAS(entradaBusca,menuFiltro,eventos,frameComScroll):
    termo = entradaBusca.get().lower().strip()
    filtro = menuFiltro.get()
    if termo == "":
        EXIBIR_NOTAS(eventos,frameComScroll)
        return
    #"Todos", "NºNota Geral", "NºNota Cliente", "Apelido", "Periodicidade", "Total da Nota"
    filtrados = []

    for evento in eventos:
        notaGeral = str(evento[0]).lower()
        apelido = str(evento[1]).lower()
        apelido = str(evento[2]).lower()
        nome = OBTER_NOME(apelido).lower()

        periodicidade = evento[5].lower()
        observacao = str(evento[6]).lower()
        valor_str = str(evento[7]).lower()
        if filtro == "Todos":
            if (
                    termo in notaGeral or termo in apelido or termo in apelido or termo in nome or termo in observacao or  termo in periodicidade or termo in valor_str):
                filtrados.append(evento)
        elif filtro == "Nome" and termo in nome:
            filtrados.append(evento)
        elif filtro == "NºNota Geral" and termo in notaGeral:
            filtrados.append(evento)
        elif filtro == "NºNota Cliente" and termo in apelido:
            filtrados.append(evento)
        elif filtro == "Apelido" and termo in apelido:
            filtrados.append(evento)
        elif filtro == "Periodicidade" and termo in periodicidade:
            filtrados.append(evento)
        elif filtro == "Total da Nota" and termo in valor_str:
            filtrados.append(evento)
    EXIBIR_NOTAS(filtrados,frameComScroll)
    frameComScroll._parent_canvas.yview_moveto(0)

btnRelacao = CTkButton(barraLateral, text="RELACAO", command=lambda:(LIMPAR_FRAMES(),OPCOES_RELACAO(),VOLTAR(*widgetsAtivos)),width=200, height=45, corner_radius=4, fg_color="#2B2B2B", text_color="white",font=("Helvetica", 16,"bold"), hover_color="#808080")
sub_relacao1 = CTkButton(barraLateral, text="ADICIONAR",command=lambda : (FRAME_DADOS("relacao",camposRelacao),WIDGET_SELECIONADO(sub_relacao1)), height=40,width=200,corner_radius=4, fg_color="#1f1f1f",
                        hover_color="#808080",text_color="white",font=("Helvetica", 14,"bold"))
sub_relacao2 = CTkButton(barraLateral, text="VISUALIZAR",command=lambda:(VISUALIZAR_NOTAS(),WIDGET_SELECIONADO(sub_relacao2)), height=40,width=200,corner_radius=4, fg_color="#1f1f1f",
                        hover_color="#808080",text_color="white",font=("Helvetica", 14,"bold"),)
btnRelacao.grid(row=4,column=0,pady=5)

frameEspacoBarraLateral = CTkFrame(barraLateral, fg_color="transparent",height=70)
frameEspacoBarraLateral.grid(row=21, column=0, padx=0, pady=10, sticky="s")

btnConfig = CTkButton(barraLateral,text="⚙️ CONFIGURAÇÃO",command=lambda:EDITAR_CONTAR(), corner_radius=20, fg_color="#4a4a4a",height=35,
                        border_color="gray",border_width=1,hover_color="#808080",text_color="white",font=("Helvetica", 14,"bold"))
btnConfig.grid(row=8, column=0, padx=10, pady=2, sticky="s")
def SAIR():
    barraLateral.place_forget()
    LIMPAR_FRAMES()
    MODULO()
    containerCentral.pack(expand=True, anchor="center")

btnSair = CTkButton(barraLateral,text="⬅️ SAIR",command=lambda:SAIR(), corner_radius=20, fg_color="#4a4a4a",height=35,
                        border_color="gray",border_width=1,hover_color="#808080",text_color="white",font=("Helvetica", 14,"bold"),)
btnSair.grid(row=9, column=0, padx=10, pady=10, sticky="s")
janela.mainloop()