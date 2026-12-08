macroScript OdainaAIHub
category:"Odaina AI Hub"
tooltip:"Odaina AI Hub experimental"
buttonText:"Odaina AI Hub"
(
    local bootstrap = (getEnvVariable "LOCALAPPDATA") + "\\OdainaAIHub\\launch.py"
    if doesFileExist bootstrap then
        python.ExecuteFile bootstrap
    else
        messageBox "Odaina AI Hub was not found. Reinstall it for this Windows user." title:"Odaina AI Hub"
)
