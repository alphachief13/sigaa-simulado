# Implantação no PythonAnywhere

1. Crie uma conta gratuita em <https://www.pythonanywhere.com>.
2. Em **Web**, clique em **Add a new web app**, escolha **Manual configuration** e **Python 3.13**.
3. Em **Consoles**, abra um console **Bash** e rode:

   ```bash
   git clone https://github.com/alphachief13/sigaa-simulado
   bash sigaa-simulado/scripts/implantar_pythonanywhere.sh
   ```

4. Volte em **Web** e preencha os dois valores que o script mostrar: **Virtualenv** e
   **Static files**.
5. Clique em **Reload** e abra o site.

Para atualizar, rode `git -C ~/sigaa-simulado pull`, depois o script, e clique em **Reload**.
