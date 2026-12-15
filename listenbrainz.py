import requests
import json
import time
from urllib.parse import urlencode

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

        if payload["count"] == 0:
            is_playing = False
            return locals()

        trackdata = payload["listens"][0]["track_metadata"]


        is_playing = True
        album = trackdata["release_name"]
        artist = trackdata["artist_name"]
        title = trackdata["track_name"]

        # Try to get cover art url from mbid
        # listenbrainz is just not returning release-group mbid for some reason, so we'll just get it from musicbrainz.
        # TODO - Add check for if listenbrainz returned a mbid, and skip this step

        print("Getting MBID")
        time.sleep(1)
        query = f'releasegroup:"{album}" AND artist:"{artist}"'
        params = {
            "query": query,
            "limit": 1,
            "fmt": "json"
        }

        mbid_url = f'https://musicbrainz.org/ws/2/release-group?{urlencode(params)}'

        print(query)
        mbid_r = requests.get(mbid_url, headers=LISTENBRAINZ_HEADERS)
        if mbid_r.status_code != 200:
            print("Something happened, so continue without imageurl")
            print(mbid_r.text)
            print(mbid_r.status_code)
            print(mbid_r.headers.get("Content-Type"))
            print(mbid_r.url)
            return locals()

        data = mbid_r.json()
        if data["count"] == 0:
            print("musicbrainz search returned no release groups")
            return locals()
        mbid = data["release-groups"][0]["id"]
        print(mbid)

        imageurl = f"https://coverartarchive.org/release-group/{mbid}/front-250"

        print(imageurl)
        print(album, artist, title)
        return locals()
    else:
        print(f"{listenbrainz_api_url}/1/user/{listenbrainz_username}/playing-now")
        print(r.status_code)
        print("It's over")
        itsover = True
        return locals()
