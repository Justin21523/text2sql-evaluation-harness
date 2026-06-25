from fastapi import APIRouter

from text2sql_harness.demo import demo_seed

router = APIRouter(prefix="/demo")


@router.post("/seed")
def seed_demo(include_llama: bool = False) -> dict:
    return demo_seed(include_llama=include_llama)
