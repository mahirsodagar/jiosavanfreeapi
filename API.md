# JioSaavn API Reference

Base URL: `https://jiosavanfreeapi.vercel.app`

A read-only JSON API over JioSaavn. Every endpoint is a `GET` request with query
string parameters. Responses are JSON with CORS enabled, so you can call the API
directly from a browser.

## Table of contents

- [How it works](#how-it-works)
- [Errors](#errors)
- [Endpoints](#endpoints)
  - [GET /song/ — search songs](#get-song--search-songs)
  - [GET /song/get/ — song by id](#get-songget--song-by-id)
  - [GET /lyrics/ — lyrics](#get-lyrics--lyrics)
  - [GET /album/ — album from URL](#get-album--album-from-url)
  - [GET /playlist/ — playlist from URL](#get-playlist--playlist-from-url)
  - [GET /result/ — resolve any JioSaavn URL](#get-result--resolve-any-jiosaavn-url)
- [The song object](#the-song-object)
- [Notes](#notes)

## How it works

The API proxies JioSaavn's public web endpoints and cleans the result:

1. It calls JioSaavn's search or details endpoint for what you asked for.
2. For each song it decrypts the media link into a direct, playable `media_url`.
3. It fixes HTML entities in names and upgrades images to 500x500.
4. Optionally it fetches lyrics for each song.

Song identifiers are JioSaavn's 8-character ids, for example `aRZbUYD7`. You
get them from search results and can pass them back to the song and lyrics
endpoints. Albums and playlists are looked up by their full JioSaavn page URL.

## Errors

Validation errors return HTTP 200 with this shape:

```json
{
  "status": false,
  "error": "Query is required to search songs!"
}
```

Check for `status === false` before using a response. Successful responses do not
include a `status` field, except `/lyrics/`, which returns `status: true`.

A lookup that finds nothing may return `null` (album, playlist) or an empty
array (search).

## Endpoints

### GET /song/ — search songs

Searches JioSaavn by song name, or returns one song if given a JioSaavn song URL.

| Parameter  | Required | Default | Description |
|------------|----------|---------|-------------|
| `query`    | yes      |         | Song name, or a `jiosaavn.com/song/...` URL. |
| `songdata` | no       | `true`  | `true` returns full song objects. `false` returns JioSaavn's lightweight search hits, which is much faster. |
| `lyrics`   | no       | `false` | `true` adds a `lyrics` field to each song. Only applies when `songdata` is `true`. |

```
GET /song/?query=tum%20hi%20ho
```

Returns an array of [song objects](#the-song-object), usually 3 to 5 results.
This is the slowest endpoint because it fetches details for every result.
Expect two to three seconds.

```
GET /song/?query=tum%20hi%20ho&songdata=false
```

Returns an array of lightweight search hits. These have no `media_url`. Use the
`id` with `/song/get/` to fetch a playable song.

```json
[
  {
    "id": "aRZbUYD7",
    "title": "Tum Hi Ho",
    "album": "Aashiqui 2",
    "description": "Aashiqui 2 · Mithoon, Arijit Singh",
    "image": "https://c.saavncdn.com/430/Aashiqui-2-Hindi-2013-50x50.jpg",
    "url": "https://www.jiosaavn.com/song/tum-hi-ho/EToxUyFpcwQ",
    "type": "song",
    "position": 1,
    "more_info": {
      "language": "hindi",
      "primary_artists": "Mithoon, Arijit Singh",
      "singers": "Arijit Singh"
    }
  }
]
```

Note that the lightweight hit uses `title` instead of `song`, and its image is
50x50. Replace `50x50` with `500x500` in the URL for a full-size image.

### GET /song/get/ — song by id

Returns one song with its playable stream URL.

| Parameter | Required | Default | Description |
|-----------|----------|---------|-------------|
| `id`      | yes      |         | JioSaavn song id, e.g. `aRZbUYD7`. |
| `lyrics`  | no       | `false` | `true` adds a `lyrics` field. |

```
GET /song/get/?id=aRZbUYD7
```

Returns a single [song object](#the-song-object). An unknown id returns:

```json
{ "status": false, "error": "Invalid Song ID received!" }
```

### GET /lyrics/ — lyrics

| Parameter | Required | Description |
|-----------|----------|-------------|
| `query`   | yes      | A song id, or a `jiosaavn.com/song/...` URL. |

```
GET /lyrics/?query=aRZbUYD7
```

```json
{
  "status": true,
  "lyrics": "Hum Tere Bin Ab Reh Nahi Sakte<br>Tere Bina Kya Wajood Mera<br>..."
}
```

Lines are separated by `<br>` tags. Split on `<br>` to render them. If the song
has no lyrics the response is `{ "status": false, "error": "'lyrics'" }`. Check
the song's `has_lyrics` field first to avoid the round trip.

### GET /album/ — album from URL

| Parameter | Required | Default | Description |
|-----------|----------|---------|-------------|
| `query`   | yes      |         | A `jiosaavn.com/album/...` URL. |
| `lyrics`  | no       | `false` | `true` adds lyrics to each song. |

```
GET /album/?query=https://www.jiosaavn.com/album/biba/98G3uzIs2qQ_
```

```json
{
  "albumid": "14990426",
  "name": "BIBA",
  "title": "BIBA",
  "year": "2019",
  "release_date": "2019-02-01",
  "primary_artists": "Marshmello, Pritam",
  "primary_artists_id": "862454, 456323",
  "image": "https://c.saavncdn.com/987/BIBA-Unknown-2019-20200813225958-500x500.jpg",
  "perma_url": "https://www.jiosaavn.com/album/biba/98G3uzIs2qQ_",
  "songs": [ /* array of song objects */ ]
}
```

### GET /playlist/ — playlist from URL

| Parameter | Required | Default | Description |
|-----------|----------|---------|-------------|
| `query`   | yes      |         | A `jiosaavn.com/featured/...` or `jiosaavn.com/s/playlist/...` URL. |
| `lyrics`  | no       | `false` | `true` adds lyrics to each song. |

```
GET /playlist/?query=https://www.jiosaavn.com/featured/romantic-hits-2020---hindi/ABiMGqjovSFuOxiEGmm6lQ__
```

```json
{
  "listid": "812472250",
  "listname": "Romantic Hits 2020 - Hindi",
  "type": "playlist",
  "list_count": "25",
  "firstname": "JioSaavn",
  "follower_count": "99497",
  "fan_count": "99,639",
  "image": "https://c.saavncdn.com/editorial/RomanticHits2020Hindi_20250411123014.jpg",
  "perma_url": "https://www.jiosaavn.com/featured/romantic-hits-2020-hindi/ABiMGqjovSFuOxiEGmm6lQ__",
  "subtitle_desc": ["1h 37m", "25 Songs", "99,639 Fans"],
  "content_list": ["_rJmbKSP", "nRTWpbub", "..."],
  "last_updated": "1772734643",
  "songs": [ /* array of song objects */ ]
}
```

`content_list` is the ordered list of song ids. `songs` holds the full objects
in the same order. The response also carries several JioSaavn-internal fields
(`uid`, `username`, `isFY`, `share`, and so on) that you can ignore.

### GET /result/ — resolve any JioSaavn URL

A convenience endpoint that detects what kind of link it was given.

| Parameter | Required | Default | Description |
|-----------|----------|---------|-------------|
| `query`   | yes      |         | A song name or any JioSaavn song, album or playlist URL. |
| `lyrics`  | no       | `false` | `true` adds lyrics. |

| Input | Behaves like |
|-------|--------------|
| Text without `saavn` in it | `/song/?query=...` with full song data |
| URL containing `/song/` | `/song/get/` for that song |
| URL containing `/album/` | `/album/` |
| Any other JioSaavn URL | `/playlist/` |

```
GET /result/?query=https://www.jiosaavn.com/song/biba/ICERW0MFfQs
```

Returns a single song object. On an unrecognised link it returns an error
object. Note that this error object has `status: true`, unlike every other
endpoint, so check for the presence of an `error` key instead.

## The song object

Every endpoint that returns full song data uses this shape. The most useful
fields are listed first. All values are strings unless noted.

```json
{
  "id": "aRZbUYD7",
  "song": "Tum Hi Ho",
  "album": "Aashiqui 2",
  "albumid": "1139549",
  "album_url": "https://www.jiosaavn.com/album/aashiqui-2/-iNdCmFNV9o_",
  "year": "2013",
  "release_date": "2013-04-04",
  "duration": "262",
  "language": "hindi",
  "singers": "Arijit Singh",
  "primary_artists": "Mithoon, Arijit Singh",
  "featured_artists": "",
  "music": "Mithoon",
  "starring": "Aditya Roy Kapur, Shraddha Kapoor",
  "label": "T-Series",
  "image": "https://c.saavncdn.com/430/Aashiqui-2-Hindi-2013-500x500.jpg",
  "media_url": "https://aac.saavncdn.com/430/5c5ea5cc00e3bff45616013226f376fe_320.mp4",
  "media_preview_url": "https://preview.saavncdn.com/430/5c5ea5cc00e3bff45616013226f376fe_96_p.mp4",
  "320kbps": "true",
  "has_lyrics": "true",
  "lyrics_snippet": "Tere Bina Kya Wajood Mera",
  "copyright_text": "© 2010 Super Cassettes Industries Private Limited",
  "explicit_content": 0,
  "play_count": 376764911,
  "perma_url": "https://www.jiosaavn.com/song/tum-hi-ho/EToxUyFpcwQ"
}
```

| Field | Meaning |
|-------|---------|
| `id` | Song id. Pass to `/song/get/` and `/lyrics/`. |
| `song` | Title. |
| `singers`, `primary_artists`, `featured_artists`, `music` | Comma-separated artist names. `music` is the composer. |
| `album`, `albumid`, `album_url` | Album the song belongs to. |
| `duration` | Length in seconds, as a string. |
| `image` | 500x500 cover art. |
| `media_url` | Direct HTTPS audio stream. Works in an `<audio>` element. 320 kbps when `320kbps` is `"true"`, else 160 kbps. |
| `media_preview_url` | Short low-quality preview clip. |
| `has_lyrics` | `"true"` or `"false"`. |
| `lyrics` | Present only when `lyrics=true` was requested. `null` if the song has none. Lines separated by `<br>`. |
| `explicit_content` | Number. `0` is clean. |
| `play_count` | Number. |
| `perma_url` | Public JioSaavn page for the song. |

The object also contains raw JioSaavn fields such as `encrypted_media_url`,
`artistMap`, `rights`, `vcode`, `vlink` and `webp`. They are passed through
unchanged and are safe to ignore.

## Notes

- **Only `GET` is supported.** There is no authentication.
- **CORS is open.** Any origin may call the API from a browser.
- **Trailing slashes matter.** Use `/song/`, not `/song`.
- **Audio URLs are temporary-ish.** JioSaavn CDN links have worked for a long time, but do not store them permanently. Store the `id` and re-fetch.
- **Cold starts.** The API runs as a serverless function. The first request after a quiet period takes a second or two longer.
- **Booleans are strings.** JioSaavn returns `"true"` and `"false"` as strings for `320kbps` and `has_lyrics`. Compare against the string.
