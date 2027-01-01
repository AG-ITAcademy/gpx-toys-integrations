# GPX Toys on Gradio

The hosted [trail](https://huggingface.co/spaces/AndreiGheorghiu/gpx-trail-intelligence), [studio](https://huggingface.co/spaces/AndreiGheorghiu/gpx-activity-studio) and [race](https://huggingface.co/spaces/AndreiGheorghiu/gpx-race-intelligence) examples are browser-only. They use fictional readings and pre-rendered sample exports. The source interface is in static/. Each deployment adds mode.txt, pass.gpx, detour.gpx and the matching PNG and MP4 examples. The [GPX Toys MCP profiles](https://gpx.toys/developers) run separately.

## Run the Gradio MCP servers

Use Python 3.13 and install requirements.txt. Set GPX_DEMO to trail, race or studio and run python app.py. Each app exposes one named MCP operation with a Gradio interface. Choose one of two invented courses. User files and arbitrary URLs are never accepted.

* Trail intelligence shows arrival in UTC and daylight. Only with explicit approval does it request weather from MET Norway, recent satellite snow observations from NASA and mobile tests from RTR via GPX Toys. Gaps in observations remain unknown.
* Race intelligence compares distance with the alternate course. Pace adds ten minutes per 100 metres of ascent. A negative margin means missing the example cutoff.
* Activity studio produces a downloadable poster, map or portrait video of the fictional route.

All exports are examples. Use [GPX Toys](https://gpx.toys/) for your own files. [Privacy](https://gpx.toys/privacy).
