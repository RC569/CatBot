personal discord bot

build docker image: `docker build -t catbot ./`

## compose.yml
```yaml
services:
    catbot:
        stdin_open: true
        tty: true
        environment:
            - DISCORD_BOT_TOKEN=
            - KOITO_APIKEY=
            - KOITO_BASEURL=
            - COPYPARTY_BASEURL=
            - COPYPARTY_USERNAME=
            - COPYPARTY_PASSWORD=
        image: catbot:latest
```
