# CS50P Final Project — Submission Checklist

## 1. Before recording the video

- [ ] Run the tests: `python -m pytest -q` (all tests must pass).
- [ ] Check the sample: `python project.py --list samples/example.py`.
- [ ] Save a Groq key: `python project.py --init YOUR_GROQ_KEY`.
- [ ] Check a real suggestion: `python project.py samples/example.py process`.
- [ ] Confirm that `.env` is **not** tracked: `git ls-files .env` should print nothing.
- [ ] Confirm that `project.py` and `test_project.py` are in the repository root.
- [ ] Confirm that `README.md` is in the repository root.

## 2. Video opening (required by CS50P)

The first section of the video must display:

- Project title: **Fonic**
- Your name: **Subhan Mammadli**
- GitHub username: **subhan-mammadli**
- edX username: **\<your edX username\>**
- City and country: **\<your city\>, \<your country\>**
- Date recorded: **\<date\>**

Write these on a title slide or show them in the terminal at the start of the
recording. The video must be **no more than 3 minutes** long. Follow
`VIDEO_SCRIPT.md` for a timed plan.

## 3. Upload the video

- [ ] Upload to YouTube.
- [ ] Set visibility to **Unlisted** (not Private).
- [ ] Copy the URL.
- [ ] Replace `<PASTE YOUR YOUTUBE URL HERE>` in `README.md` with the real URL.

## 4. Submit

From the directory that contains `README.md`, `project.py`, and
`test_project.py`:

```console
submit50 cs50/problems/2022/python/project
```

If `submit50` is not installed:

```console
pip install submit50
```

## 5. After submitting

- [ ] Wait a few minutes.
- [ ] Open <https://cs50.me/cs50p> and load your Gradebook.
- [ ] Confirm that the final project is marked as completed.

Loading the Gradebook is what triggers the certificate generation.
