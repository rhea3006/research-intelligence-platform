from fastapi import APIRouter, HTTPException, Depends
from api.services.workspace_service import (analyze_workspace_service,
                                            summarize_paper_service,)
from api.services.auth_service import get_current_user
from api.models import (WorkspaceAnalysisRequest,WorkspaceAnalysisResponse,
                        PaperSummaryRequest,PaperSummaryResponse,
                        PaperQuestionRequest,PaperQuestionResponse,)
from api.services.rag_service import answer_question
from api.database import get_paper_by_id
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/workspace/analyze",
    response_model=WorkspaceAnalysisResponse,
)
def analyze_workspace(
    request: WorkspaceAnalysisRequest,
    current_user: int = Depends(get_current_user),
):
    return analyze_workspace_service(request, current_user)


@router.post(
    "/workspace/summarize",
    response_model=PaperSummaryResponse,
)
def summarize_paper(
    request: PaperSummaryRequest,
    current_user: int = Depends(get_current_user),
):
    try:
        return summarize_paper_service(
            request.arxiv_id,
            current_user,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )


@router.post(
    "/workspace/ask",
    response_model=PaperQuestionResponse,
)
def ask_paper_question(
    request: PaperQuestionRequest,
    current_user: int = Depends(get_current_user),
):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=422,
            detail="Question cannot be empty.",
        )

    if not 1 <= request.limit <= 10:
        raise HTTPException(
            status_code=422,
            detail="Retrieval limit must be between 1 and 10.",
        )

    paper = get_paper_by_id(request.arxiv_id)

    if not paper:
        raise HTTPException(
            status_code=404,
            detail="Paper not found.",
        )

    try:
        result = answer_question(
            query=question,
            arxiv_id=request.arxiv_id,
            limit=request.limit,
        )

        if result["retrieved_count"] == 0:
            raise HTTPException(
                status_code=422,
                detail="No relevant paper passages were found.",
            )

        return result

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Paper Q&A failed for arxiv_id=%s",
            request.arxiv_id,
        )

    raise HTTPException(
        status_code=502,
        detail="Unable to generate an answer at this time.",
    )
