"""
Demonstration workflow showing multi-agent orchestration in action.

This example shows how to:
1. Register multiple agents
2. Delegate tasks based on capabilities
3. Track task execution
4. Retrieve results
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.orchestrator import MultiAgentOrchestrator
from src.xmp_packet import AgentRegistration, AgentCapability, TaskRequest


async def demo_basic_workflow():
    """Demonstrate basic multi-agent workflow."""
    print("\n" + "="*60)
    print("Claude Multi-Agent Orchestrator - Demo Workflow")
    print("="*60 + "\n")

    # Create orchestrator
    orchestrator = MultiAgentOrchestrator()

    # Step 1: Register agents
    print("Step 1: Registering AI agents...")
    print("-" * 60)

    agents = [
        AgentRegistration(
            agent_id="text-gen-001",
            agent_name="GPT-4 Text Generator",
            capabilities=[AgentCapability.TEXT_GENERATION, AgentCapability.SUMMARIZATION],
            endpoint="http://localhost:8001"
        ),
        AgentRegistration(
            agent_id="code-gen-001",
            agent_name="Codex Code Generator",
            capabilities=[AgentCapability.CODE_GENERATION],
            endpoint="http://localhost:8002"
        ),
        AgentRegistration(
            agent_id="data-analyst-001",
            agent_name="Data Analysis Specialist",
            capabilities=[AgentCapability.DATA_ANALYSIS],
            endpoint="http://localhost:8003"
        ),
    ]

    for agent in agents:
        orchestrator.register_agent(agent)
        print(f"  ✓ Registered: {agent.agent_name}")
        print(f"    - ID: {agent.agent_id}")
        print(f"    - Capabilities: {[cap.value for cap in agent.capabilities]}")
        print(f"    - Endpoint: {agent.endpoint}")
        print()

    # Step 2: Show capabilities summary
    print("\nStep 2: Capability Summary")
    print("-" * 60)
    summary = orchestrator.get_agent_capabilities_summary()
    for capability, agent_names in summary.items():
        if agent_names:
            print(f"  {capability}: {', '.join(agent_names)}")

    # Step 3: Delegate tasks
    print("\n\nStep 3: Delegating Tasks")
    print("-" * 60)

    tasks = [
        TaskRequest(
            task_description="Generate a creative story about AI collaboration",
            required_capabilities=[AgentCapability.TEXT_GENERATION],
            input_data={"topic": "AI collaboration", "length": "short"},
            priority=8
        ),
        TaskRequest(
            task_description="Write a Python function to calculate fibonacci numbers",
            required_capabilities=[AgentCapability.CODE_GENERATION],
            input_data={"language": "python", "function_name": "fibonacci"},
            priority=7
        ),
        TaskRequest(
            task_description="Analyze sales data and provide insights",
            required_capabilities=[AgentCapability.DATA_ANALYSIS],
            input_data={"data_source": "sales_2024.csv"},
            priority=9
        ),
    ]

    task_ids = []
    for i, task in enumerate(tasks, 1):
        try:
            task_id = await orchestrator.delegate_task(task)
            task_ids.append(task_id)
            print(f"  ✓ Task {i} delegated: {task_id}")
            print(f"    Description: {task.task_description}")
            print(f"    Required: {[cap.value for cap in task.required_capabilities]}")
            print()
        except ValueError as e:
            print(f"  ✗ Task {i} failed: {e}")
            print()

    # Step 4: Monitor task progress
    print("\nStep 4: Monitoring Task Execution")
    print("-" * 60)

    # Wait a bit for tasks to process
    await asyncio.sleep(2)

    for task_id in task_ids:
        status = await orchestrator.get_task_status(task_id)
        if status:
            print(f"  Task: {task_id}")
            print(f"    Status: {status.status}")
            print(f"    Agent: {status.assigned_agent}")
            if status.result:
                print(f"    Result preview: {str(status.result)[:100]}...")
            if status.error:
                print(f"    Error: {status.error}")
            print()

    # Step 5: Wait for completion and show results
    print("\nStep 5: Waiting for Task Completion")
    print("-" * 60)

    for task_id in task_ids:
        try:
            print(f"  Waiting for {task_id}...")
            result = await orchestrator.wait_for_task(task_id)
            print(f"  ✓ Completed: {result.status}")
            if result.result:
                print(f"    Result keys: {list(result.result.keys())}")
            print()
        except Exception as e:
            print(f"  ✗ Error: {e}")
            print()

    # Summary
    print("\n" + "="*60)
    print("Demo Complete!")
    print("="*60)
    print(f"\nTotal agents registered: {len(orchestrator.agents)}")
    print(f"Total tasks processed: {len(task_ids)}")

    successful = sum(1 for tid in task_ids
                    if orchestrator.tasks.get(tid) and
                    orchestrator.tasks[tid].status == "completed")
    print(f"Successful: {successful}")
    print(f"Failed: {len(task_ids) - successful}")
    print()


async def demo_workflow_chaining():
    """Demonstrate chaining tasks across multiple agents."""
    print("\n" + "="*60)
    print("Advanced Demo: Task Chaining")
    print("="*60 + "\n")

    orchestrator = MultiAgentOrchestrator()

    # Register a multi-capability agent
    orchestrator.register_agent(
        AgentRegistration(
            agent_id="multi-agent-001",
            agent_name="Multi-Capability Agent",
            capabilities=[
                AgentCapability.TEXT_GENERATION,
                AgentCapability.SUMMARIZATION,
                AgentCapability.CODE_GENERATION
            ],
            endpoint="http://localhost:8004"
        )
    )

    # Task 1: Generate text
    print("Task 1: Generate a technical article...")
    task1_id = await orchestrator.delegate_task(
        TaskRequest(
            task_description="Write a technical article about microservices",
            required_capabilities=[AgentCapability.TEXT_GENERATION],
            input_data={"topic": "microservices", "length": "medium"}
        )
    )

    # Wait for completion
    task1_result = await orchestrator.wait_for_task(task1_id)
    print(f"✓ Article generated\n")

    # Task 2: Summarize the article
    print("Task 2: Summarize the generated article...")
    task2_id = await orchestrator.delegate_task(
        TaskRequest(
            task_description="Summarize the technical article",
            required_capabilities=[AgentCapability.SUMMARIZATION],
            input_data={
                "text": task1_result.result.get("generated_text", ""),
                "max_length": 100
            }
        )
    )

    task2_result = await orchestrator.wait_for_task(task2_id)
    print(f"✓ Summary created\n")

    print("Workflow chain completed successfully!")
    print()


if __name__ == "__main__":
    print("\nNOTE: This demo requires example agents to be running.")
    print("Start agents in separate terminals:")
    print("  python examples/example_agent.py --agent-type text --port 8001")
    print("  python examples/example_agent.py --agent-type code --port 8002")
    print("  python examples/example_agent.py --agent-type data --port 8003")
    print("  python examples/example_agent.py --agent-type multi --port 8004")
    print("\nOr run without agents to see the orchestration logic (tasks will remain pending)")
    print()

    choice = input("Run demo? (y/n): ")
    if choice.lower() == 'y':
        asyncio.run(demo_basic_workflow())

        choice2 = input("\nRun advanced workflow demo? (y/n): ")
        if choice2.lower() == 'y':
            asyncio.run(demo_workflow_chaining())
