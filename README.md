# SilentVoice

Two hand shapes, shown one after the other to a normal webcam, become a full sentence that the
computer reads out. 11 hand shapes give 121 two-shape combinations, each mapped to a phrase such
as "Hello my friend, how are you?" or "Emergency, I need assistance."

The project has two parts:

- **`camera.py`** reads the webcam with MediaPipe hand tracking, recognises the hand shapes,
  shows the sentence on screen and speaks it.
- **`app.py`** is a Streamlit page for finding a phrase by meaning. Type what you want to say
  ("I need help", "see you later") and it shows the closest phrases and the two hand shapes for
  each, using a sentence-embedding model (all-MiniLM-L6-v2).

## Run it

Python 3.10 to 3.12 (MediaPipe's hand tracking API is not available on 3.13).

```
pip install -r requirements.txt

python camera.py        # the webcam translator, press q to quit
streamlit run app.py    # the phrase finder, opens in the browser
```

Speech uses the system voice: Windows and macOS work out of the box; on Linux install `espeak`.

The repository also opens in GitHub Codespaces with everything installed; the phrase finder
starts on port 8501.

## Hand shapes

Open, Fist, Index, Two, Three, Four, Pinky, Rock, Thumb, Call, Gun.
