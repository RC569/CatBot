import requests
import json

def get_current_track(koito_base_url, koito_api_url, KOITO_AUTH_HEADER):
    r = requests.get(f"{koito_api_url}/now-playing", headers=KOITO_AUTH_HEADER)
    if r.status_code == 200:
        data = r.json()
        if data["currently_playing"] != True:
            is_playing = False
            return locals()
        else:
            is_playing = data["currently_playing"]
            title = data["track"]["title"]
            artist = data["track"]["artists"][0]["name"]
            albumid = data["track"]["album_id"]
            imageurl = koito_base_url + data["track"]["image"]["large"]

            if albumid:
                r = requests.get(f"{koito_api_url}/album/{albumid}", headers=KOITO_AUTH_HEADER)
                data = r.json()

                album = data["title"]
                albumartist = data["artists"][0]["name"]

            return locals()

    else:
        print(f"{koito_api_url}/now-playing")
        print(r.status_code)
        print("It's over")
        itsover = True
        return locals()
