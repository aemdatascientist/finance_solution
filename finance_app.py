#!/usr/bin/env python
# coding: utf-8

# In[3]:


import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

class ControleFinanceiro:
    def __init__(self, root):
        self.root = root
        self.root.title("Controle Financeiro Pessoal")
        self.root.geometry("800x600")
        
        # Categorias padrão com percentuais recomendados
        self.categorias = {
            "Moradia": 30,
            "Alimentação": 15,
            "Transporte": 15,
            "Saúde": 5,
            "Educação": 5,
            "Lazer": 5,
            "Vestuário": 5,
            "Poupança": 10,
            "Emergência": 5,
            "Outros": 5
        }
        
        self.renda = 0
        self.gastos = {categoria: 0 for categoria in self.categorias}
        
        # Arquivo para salvar dados
        self.arquivo_dados = "dados_financeiros.json"
        self.carregar_dados()
        
        self.criar_interface()
    
    def criar_interface(self):
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configuração da renda
        renda_frame = ttk.LabelFrame(main_frame, text="Configuração de Renda", padding="10")
        renda_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(renda_frame, text="Renda Mensal (R$):").grid(row=0, column=0, sticky=tk.W)
        self.renda_var = tk.StringVar(value=str(self.renda))
        renda_entry = ttk.Entry(renda_frame, textvariable=self.renda_var, width=15)
        renda_entry.grid(row=0, column=1, padx=(10, 0))
        
        ttk.Button(renda_frame, text="Definir Renda", command=self.definir_renda).grid(row=0, column=2, padx=(10, 0))
        
        # Frame para adicionar gastos
        gasto_frame = ttk.LabelFrame(main_frame, text="Adicionar Gasto", padding="10")
        gasto_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(gasto_frame, text="Valor (R$):").grid(row=0, column=0, sticky=tk.W)
        self.valor_var = tk.StringVar()
        valor_entry = ttk.Entry(gasto_frame, textvariable=self.valor_var, width=15)
        valor_entry.grid(row=0, column=1, padx=(10, 0))
        
        ttk.Label(gasto_frame, text="Categoria:").grid(row=0, column=2, sticky=tk.W, padx=(20, 0))
        self.categoria_var = tk.StringVar()
        categoria_combo = ttk.Combobox(gasto_frame, textvariable=self.categoria_var, 
                                     values=list(self.categorias.keys()), state="readonly", width=15)
        categoria_combo.grid(row=0, column=3, padx=(10, 0))
        categoria_combo.set("Alimentação")
        
        ttk.Button(gasto_frame, text="Adicionar Gasto", command=self.adicionar_gasto).grid(row=0, column=4, padx=(10, 0))
        
        # Frame para exibir o resumo
        resumo_frame = ttk.LabelFrame(main_frame, text="Resumo Financeiro", padding="10")
        resumo_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Treeview para mostrar dados
        columns = ('Categoria', 'Recomendado', 'Gasto Atual', 'Status', 'Diferença')
        self.tree = ttk.Treeview(resumo_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=140, anchor=tk.CENTER)
        
        self.tree.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar para o treeview
        scrollbar = ttk.Scrollbar(resumo_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.grid(row=0, column=2, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Botões de ação
        botoes_frame = ttk.Frame(main_frame)
        botoes_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Button(botoes_frame, text="Zerar Gastos", command=self.zerar_gastos).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(botoes_frame, text="Salvar Dados", command=self.salvar_dados).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(botoes_frame, text="Atualizar", command=self.atualizar_resumo).pack(side=tk.LEFT)
        
        # Label para mostrar total gasto
        self.total_label = ttk.Label(main_frame, text="", font=('Arial', 12, 'bold'))
        self.total_label.grid(row=4, column=0, columnspan=2, pady=10)
        
        self.atualizar_resumo()
    
    def definir_renda(self):
        try:
            self.renda = float(self.renda_var.get().replace(',', '.'))
            if self.renda <= 0:
                raise ValueError
            self.atualizar_resumo()
            messagebox.showinfo("Sucesso", f"Renda definida: R$ {self.renda:.2f}")
        except ValueError:
            messagebox.showerror("Erro", "Por favor, insira um valor válido para a renda.")
    
    def adicionar_gasto(self):
        try:
            valor = float(self.valor_var.get().replace(',', '.'))
            categoria = self.categoria_var.get()
            
            if valor <= 0:
                raise ValueError
            if not categoria:
                messagebox.showerror("Erro", "Por favor, selecione uma categoria.")
                return
            
            self.gastos[categoria] += valor
            self.valor_var.set("")
            self.atualizar_resumo()
            
            messagebox.showinfo("Sucesso", f"Gasto de R$ {valor:.2f} adicionado à categoria {categoria}")
            
        except ValueError:
            messagebox.showerror("Erro", "Por favor, insira um valor válido.")
    
    def atualizar_resumo(self):
        # Limpar dados anteriores
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        if self.renda == 0:
            self.total_label.config(text="⚠️ Defina sua renda primeiro", foreground="red")
            return
        
        total_gasto = sum(self.gastos.values())
        
        for categoria, percentual in self.categorias.items():
            valor_recomendado = (self.renda * percentual) / 100
            gasto_atual = self.gastos[categoria]
            diferenca = gasto_atual - valor_recomendado
            
            # Categorias especiais que devem alertar quando estão abaixo
            categorias_importante_minimo = ["Educação", "Poupança", "Emergência"]
            
            if gasto_atual > valor_recomendado:
                status = "⚠️ EXCESSO"
                tag = "excesso"
            elif categoria in categorias_importante_minimo and gasto_atual < valor_recomendado:
                status = "⚠️ ABAIXO"
                tag = "abaixo"
            else:
                status = "✅ OK"
                tag = "ok"
            
            self.tree.insert('', 'end', values=(
                categoria,
                f"R$ {valor_recomendado:.2f}",
                f"R$ {gasto_atual:.2f}",
                status,
                f"R$ {diferenca:+.2f}"
            ), tags=(tag,))
        
        # Configurar cores
        self.tree.tag_configure("ok", foreground="green")
        self.tree.tag_configure("excesso", foreground="red")
        self.tree.tag_configure("abaixo", foreground="orange")
        
        # Atualizar label do total
        percentual_gasto = (total_gasto / self.renda) * 100 if self.renda > 0 else 0
        self.total_label.config(
            text=f"Total Gasto: R$ {total_gasto:.2f} de R$ {self.renda:.2f} ({percentual_gasto:.1f}%)",
            foreground="red" if total_gasto > self.renda else "green"
        )
    
    def zerar_gastos(self):
        if messagebox.askyesno("Confirmação", "Deseja zerar todos os gastos?"):
            self.gastos = {categoria: 0 for categoria in self.categorias}
            self.atualizar_resumo()
            messagebox.showinfo("Sucesso", "Todos os gastos foram zerados.")
    
    def salvar_dados(self):
        dados = {
            'renda': self.renda,
            'gastos': self.gastos
        }
        try:
            with open(self.arquivo_dados, 'w') as f:
                json.dump(dados, f, indent=2)
            messagebox.showinfo("Sucesso", "Dados salvos com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar dados: {str(e)}")
    
    def carregar_dados(self):
        if os.path.exists(self.arquivo_dados):
            try:
                with open(self.arquivo_dados, 'r') as f:
                    dados = json.load(f)
                self.renda = dados.get('renda', 0)
                self.gastos = dados.get('gastos', {categoria: 0 for categoria in self.categorias})
                
                # Garantir que todas as categorias existam
                for categoria in self.categorias:
                    if categoria not in self.gastos:
                        self.gastos[categoria] = 0
                        
            except Exception as e:
                print(f"Erro ao carregar dados: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ControleFinanceiro(root)
    root.mainloop()

