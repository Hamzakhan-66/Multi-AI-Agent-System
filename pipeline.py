from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

def run_research_pipeline(topic: str) -> dict:
    state = {}

    # search agent working
    print("\n " + "=" * 50)
    print("Step 1 - search agent is working...")
    print("=" * 50)

    search_agent = build_search_agent()

    search_result = search_agent.invoke({
        "messages": [
            ("user", f"Find recent, reliable and detailed information about: {topic}")
        ]
    })

    state["search_results"] = search_result['messages'][-1].content

    print("\nSearch Results:")
    print(state['search_results'])

    # step 2 - reader agent
    print("\n" + "=" * 50)
    print("Step 2 - reader agent is working...")
    print("=" * 50)

    reader_agent = build_reader_agent()

    reader_result = reader_agent.invoke({
        "messages": [
            (
                "user",
                f"Read and summarize recent, reliable and detailed information about: {topic}\n"
                f"Search Results:\n{state['search_results'][:800]}"
            )
        ]
    })

    state["scraped_content"] = reader_result['messages'][-1].content

    print("\nScraped Content:")
    print(state['scraped_content'])

    # step 3 - writer chain
    print("\n" + "=" * 50)
    print("Step 3 - writer chain is working...")
    print("=" * 50)

    research_combined = (
        f"SEARCH RESULTS:\n{state['search_results']}\n\n"
        f"DETAILED SCRAPED CONTENT:\n{state['scraped_content']}"
    )

    state["report"] = writer_chain.invoke({
        "topic": topic,
        "research": research_combined
    })

    print("\nFinal Report:\n")
    print(state['report'])

    # step 4 - critic chain
    print("\n" + "=" * 50)
    print("Step 4 - critic chain is working...")
    print("=" * 50)

    state['feedback'] = critic_chain.invoke({
        "report": state['report']
    })

    print("\nCritique:\n")
    print(state['feedback'])

    return state


if __name__ == "__main__":
    topic = input("\nEnter a research topic: ")
    run_research_pipeline(topic)