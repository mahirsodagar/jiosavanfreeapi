import requests
import endpoints
import helper
import json
from traceback import print_exc
import re


def parse_json(text):
    """Parse a JioSaavn API response.

    The responses are valid JSON. The legacy unicode-escape pass turns
    escaped quotes inside strings (e.g. the "trivia" field) into bare
    quotes and corrupts the document, so only fall back to it if the raw
    text does not parse.
    """
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        text = text.encode().decode('unicode-escape')
        text = re.sub(r'\(From "([^"]+)"\)', r"(From '\1')", text)
        return json.loads(text)


def search_for_song(query, lyrics, songdata):
    if query.startswith('http') and 'saavn.com' in query:
        id = get_song_id(query)
        return get_song(id, lyrics)

    search_base_url = endpoints.search_base_url+query
    response = parse_json(requests.get(search_base_url).text)
    song_response = response['songs']['data']
    if not songdata:
        return song_response
    songs = []
    for song in song_response:
        id = song['id']
        song_data = get_song(id, lyrics)
        if song_data:
            songs.append(song_data)
    return songs


def get_song(id, lyrics):
    try:
        song_details_base_url = endpoints.song_details_base_url+id
        song_response = parse_json(requests.get(song_details_base_url).text)
        song_data = helper.format_song(song_response[id], lyrics)
        if song_data:
            return song_data
    except Exception:
        print_exc()
        return None


def get_song_id(url):
    res = requests.get(url)
    try:
        return(res.text.split('"pid":"'))[1].split('","')[0]
    except IndexError:
        return res.text.split('"song":{"type":"')[1].split('","image":')[0].split('"id":"')[-1]


def get_album(album_id, lyrics):
    songs_json = []
    try:
        response = requests.get(endpoints.album_details_base_url+album_id)
        if response.status_code == 200:
            songs_json = parse_json(response.text)
            return helper.format_album(songs_json, lyrics)
    except Exception as e:
        print(e)
        return None


def get_album_id(input_url):
    res = requests.get(input_url)
    try:
        return res.text.split('"album_id":"')[1].split('"')[0]
    except IndexError:
        return res.text.split('"page_id","')[1].split('","')[0]


def get_playlist(listId, lyrics):
    try:
        response = requests.get(endpoints.playlist_details_base_url+listId)
        if response.status_code == 200:
            songs_json = parse_json(response.text)
            return helper.format_playlist(songs_json, lyrics)
        return None
    except Exception:
        print_exc()
        return None


def get_playlist_id(input_url):
    res = requests.get(input_url).text
    try:
        return res.split('"type":"playlist","id":"')[1].split('"')[0]
    except IndexError:
        return res.split('"page_id","')[1].split('","')[0]


def get_lyrics(id):
    url = endpoints.lyrics_base_url+id
    lyrics_json = requests.get(url).text
    lyrics_text = json.loads(lyrics_json)
    return lyrics_text['lyrics']
