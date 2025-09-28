from fastapi import APIRouter, Request, HTTPException
from botbuilder.core import (
    BotFrameworkAdapter,
    TurnContext,
    ConversationState,
    MemoryStorage,
)
from botbuilder.schema import Activity
import json
from app.settings import get_settings

router = APIRouter()
settings = get_settings()

memory = MemoryStorage()
conversation_state = ConversationState(memory)

# Create adapter with proper initialization
if settings.BOT_APP_ID and settings.BOT_APP_PASSWORD:
    from botbuilder.core import BotFrameworkAdapterSettings

    adapter_settings = BotFrameworkAdapterSettings(
        app_id=settings.BOT_APP_ID, app_password=settings.BOT_APP_PASSWORD
    )
    adapter = BotFrameworkAdapter(adapter_settings)
else:
    # Development mode without auth
    from botbuilder.core import BotFrameworkAdapterSettings

    empty_settings = BotFrameworkAdapterSettings(app_id="", app_password="")
    adapter = BotFrameworkAdapter(empty_settings)


@router.post("/api/messages")
async def messages(req: Request):
    body = await req.body()
    try:
        activity = Activity().deserialize(json.loads(body))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    async def aux_func(turn_context: TurnContext):
        if turn_context.activity.type == "message":
            text = (turn_context.activity.text or "").strip()
            if text.lower().startswith("help"):
                await turn_context.send_activity(
                    "Send a question or start with 'ingest' (admin)."
                )
            else:
                await turn_context.send_activity(f"Echo (placeholder RAG): {text}")
        else:
            await turn_context.send_activity(
                f"Unhandled activity type: {turn_context.activity.type}"
            )

    await adapter.process_activity(activity, "", aux_func)
    return {"status": "ok"}
