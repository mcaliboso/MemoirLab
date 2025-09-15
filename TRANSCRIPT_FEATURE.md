# Transcript Export Feature

## Overview
The Live Interview Copilot now includes a complete transcript export system that allows you to view and download transcripts from past interviews.

## Features

### 1. Session Management
- **View Past Sessions**: See all completed interviews with timestamps and event counts
- **Session History**: Sessions are automatically saved and can be accessed anytime
- **Session Metadata**: Each session includes creation date and event count

### 2. Transcript Generation
- **Automatic Processing**: Transcripts are generated from saved session data
- **Formatted Output**: Clean, readable markdown format with proper speaker labels
- **Time Stamps**: Includes timing information for each transcript chunk
- **Speaker Identification**: Clearly labels who is speaking (SENIOR, etc.)

### 3. Export Options
- **Markdown Download**: Download transcripts as `.md` files
- **Text Preview**: View transcripts directly in the browser
- **Formatted Display**: Clean, readable format with proper styling

## How to Use

### Viewing Past Sessions
1. Open the application at `http://localhost:3000`
2. You'll see a "Past Interviews" section
3. Click on any session to view its transcript

### Downloading Transcripts
1. Select a session from the list
2. Click "Download Markdown" to save the transcript file
3. The file will be saved as `transcript-{session_id}.md`

### Transcript Format
The generated transcripts include:
- Session ID and date
- Formatted conversation with speaker labels
- Automatic disclaimers about AI processing
- Clean, readable markdown format

## API Endpoints

### List Sessions
```
GET /api/sessions
```
Returns a list of all available sessions with metadata.

### Get Transcript (Text)
```
GET /api/session/{session_id}/transcript/text
```
Returns the transcript as JSON with the formatted text.

### Download Transcript (File)
```
GET /api/session/{session_id}/transcript
```
Downloads the transcript as a markdown file.

## File Storage

### Session Data
- **Location**: `backend/data/session-{session_id}.jsonl`
- **Format**: JSONL (one JSON object per line)
- **Content**: All interview events including transcript chunks, entities, coverage updates

### Generated Transcripts
- **Location**: `backend/data/transcript-{session_id}.md`
- **Format**: Markdown
- **Content**: Formatted transcript ready for reading or further processing

## Example Transcript

```markdown
# Interview Transcript
**Session ID:** session_1757118706418
**Date:** September 05, 2024 at 05:30 PM

---

**SENIOR:** Hello, my name is John and I grew up in Chicago in the 1950s. My father worked at the steel mill and my mother stayed home with us kids. We lived in a small house on the South Side near the stockyards. I remember the smell of the stockyards and the sound of the trains. Those were simpler times, but we didn't have much money.

---

*This transcript was generated automatically from audio recording.*
*Please review for accuracy and completeness.*
```

## Next Steps

This transcript system provides the foundation for:
- Story Map generation
- Chapter Card creation
- Archive package assembly
- Mini-narrative drafting

The saved session data contains all the information needed to generate these additional deliverables.
