macroScript OdainaAIHub
category:"Odaina AI Hub"
tooltip:"Odaina AI Hub experimental"
buttonText:"Odaina AI Hub"
(
    local localAppData = systemTools.getEnvVariable "LOCALAPPDATA"
    if localAppData == undefined or localAppData == "" then
        messageBox "LOCALAPPDATA is not available. Check your Windows user environment and restart 3ds Max." title:"Odaina AI Hub"
    else
    (
        local bootstrap = localAppData + "\\OdainaAIHub\\launch.py"
        if doesFileExist bootstrap then
            python.ExecuteFile bootstrap
        else
            messageBox "Odaina AI Hub was not found. Reinstall it for this Windows user." title:"Odaina AI Hub"
    )
)
