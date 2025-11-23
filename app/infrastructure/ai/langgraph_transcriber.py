from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from openai import OpenAI
from app.core.config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)

class GraphState(TypedDict):
    audio_path: str | None
    transcription: str | None
    error: str | None

def transcribe_audio_node(state: GraphState) -> GraphState:
    '''Transcribes the audio file at the given path using OPENAI's Whisper model'''

    try:
        audio_path = state.get("audio_path")
        if not audio_path:
            return {"error": "Audio path not provided in state"}

        with open(audio_path, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(model="whisper-1", file=audio_file)
        return {"transcription": transcription.text}
    except Exception as e:
        return {"error": f"Failed to transcribe audio: {str(e)}"}

class LangGraphTranscriber:
    def __init__(self):
        workflow = StateGraph(GraphState)
        workflow.add_node("transcribe", transcribe_audio_node)
        workflow.set_entry_point("transcribe")
        workflow.add_edge("transcribe", END)
        self.app = workflow.compile()


    def run(self, audio_path: str) -> dict:
        '''
        Runs the transcription graph
        :param audio_path:
        :return:
        '''
        inputs = {'audio_path': audio_path}
        final_state = self.app.invoke(inputs)
        return final_state
