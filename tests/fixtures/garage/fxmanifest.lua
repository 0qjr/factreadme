fx_version 'cerulean'
game 'gta5'
lua54 'yes'

name 'Garage'
description "Player's garage with vehicle storage"
version '1.0.0'

shared_scripts {
    '@ox_lib/init.lua',
    'config.lua',
}

client_script 'client/main.lua'

server_scripts {
    '@oxmysql/lib/MySQL.lua',
    'server/main.lua',
}

ui_page 'html/index.html'
files { 'html/*' }

dependencies {
    '/server:7290',
    'oxmysql',
}
