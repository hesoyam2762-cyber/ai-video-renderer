from scripts.upload_youtube_from_actions import AuthorizedSession, credentials, EXPECTED_CHANNEL_ID
import re
s=AuthorizedSession(credentials())
api="https://www.googleapis.com/youtube/v3/"
def get(endpoint, **params):
    r=s.get(api+endpoint,params=params,timeout=35)
    r.raise_for_status()
    return r.json()
channels=get("channels",part="contentDetails",mine="true")["items"]
channel=next((x for x in channels if x["id"]==EXPECTED_CHANNEL_ID),None)
if not channel:
    raise SystemExit("Cannot verify uploads: connected YouTube channel differs from the intended owner")
uploads=channel["contentDetails"]["relatedPlaylists"]["uploads"]
page=None
count=0
while True:
    params=dict(part="snippet",playlistId=uploads,maxResults=50)
    if page: params["pageToken"]=page
    data=get("playlistItems",**params)
    for x in data["items"]:
        title=x["snippet"].get("title","").casefold()
        title=re.sub(r"[^a-z0-9 ]+", " ", title)
        if re.search(r"computer.{0,9}us(e|ing)|\b(ai|browser|desktop|autonomous) agents?\b|\boperator\b|ai.{0,14}(us(e|es|ing)|control(s|ling)?).{0,14}(computer|desktop|browser)",title):
            raise SystemExit("Potential duplicate title on AVERO 09; stopped before narration")
        count+=1
    page=data.get("nextPageToken")
    if not page: break
print(f"Checked {count} titles on the intended channel; no match for this topic.")
