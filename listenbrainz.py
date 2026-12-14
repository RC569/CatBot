import requests
import json

def get_current_track(listenbrainz_api_url, LISTENBRAINZ_HEADERS, listenbrainz_username):
    url = f'{listenbrainz_api_url}/1/user/{listenbrainz_username}/playing-now'
    print(LISTENBRAINZ_HEADERS)

    r = requests.get(url, headers=LISTENBRAINZ_HEADERS)
    if r.status_code == 200:
        print(r.text)
        print(r.status_code)
        print(r.headers.get("Content-Type"))
        print(r.url)

        if r.headers.get("Content-Type") != "application/json":
            bullshit = True # ctx.send listenbrainz returned some bullshit (probably a verification screen)
            return
        data = r.json()
        print(data)

        payload = data["payload"]
        trackdata = payload["listens"][0]["track_metadata"]

        if payload["count"] == 0:
            is_playing = False
            return locals()

        is_playing = True
        album = trackdata["release_name"]
        artist = trackdata["artist_name"]
        title = trackdata["track_name"]

        print(album, artist, title)
        return locals()
    else:
        print(f"{listenbrainz_api_url}/1/user/{listenbrainz_username}/playing-now")
        print(r.status_code)
        print("It's over")
        itsover = True
        return locals()
