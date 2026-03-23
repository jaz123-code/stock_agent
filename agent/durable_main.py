from dbos import DBOS, DBOSConfig
from pydantic_ai import Agent
from pydantic_ai.durable_exe.dbos import DBOSAgent
from agent.main import orchestrator

#intilize dbos
dbos_config: DBOSConfig={
    'name': 'stocks_agent_v3',
    'system_database_url': 'sqlite:///./users.db'

}
DBOS(config=dbos_config)
# 2. Wrap your agent for Durable Execution
# This is the 'magic' line that enables checkpointing
durable_agent=DBOSAgent(orchestrator)

async def run_durable_debate(ticker: str):
    # This call now survives server restarts!
    # If it fails at step 2, it resumes at step 2.
    result=await durable_agent.run(f"Final verdict for {ticker}")
    return result.data