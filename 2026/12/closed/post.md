# Open source, by invitation

In [a previous post](https://lemire.me/blog/2026/12/24/the-pull-request-explosion/), I explained that I receive too many code contributions (*pull requests*). 

It is draining all my attention. Each day. Every day.

What to do?

Some folks suggested that I delegate to an AI. But it has problems. 

- Am I expected to be held responsible if my AI agent introduces a backdoor in a library that ends up being used by millions of people? You might object that McDonald's is responsible for the quality of its burgers even though it cannot possibly monitor fully all its cooks all the time. But I am not a mere brand. I am an individual, and my name is on these projects. I cannot accept responsibility over complex engineering projects if I don't invest time to understand and monitor them properly.
- People invest time in open source for various reasons. In my case, I have been working on open source software as a research activity. Specifically, my goal has been to further the practice of software. I sought to demonstrate that software could be more efficient, faster. It was a highly successful approach. Communicating my idea with industrial-strength software was a genius move. I am surprised, as an academic, that so few professors did the same. However, this motivation is over the minute I start delegating my understanding. So what would be the purpose of continuing?
- You can take my open source projects, clone them. Rewrite them in the new [Blood programming language](https://blood-lang.org). You can use them inside your business (and never tell me about it). This was always an option. And it is fine. So I don't owe it to you to take your code. You cannot put your code inside mine any time you want.


I used to pay close attention to code contributions. Really smart people who were willing to spend days crafting a new function or fixing a complicated bug... this was really important to me. It led me to meet really smart people. I made lots of friends this way.

Yet, at this point, Opus 5.6 or any other leading model can basically generate the code from a mere prompt. So the value of a code contribution has fallen greatly.

Yet my attention is as scarce as ever. And code contributions consume my attention.

I believe that, in the era of AI programming, protecting your attention is the most important feature of any programming strategy.

My colleague Jauvin argues that work is being redefined as [*the act of being conscious of something, of devoting a certain shred of your attention budget to it*](https://cjauvin.github.io/posts/attention-economy-and-work/).


What AI can do is consume your attention. AI can generate endless amounts of code, images, videos. Thus it can become a black hole of attention. It can drain you.

Or, you can take charge and put guard rails so that your attention is preserved. 

So I closed pull requests to the public on most of my open-source projects, including simdjson, simdutf, fast_float and the Roaring bitmaps. Only invited collaborators can open a pull request.

Folks can still use the code, modify it and redistribute it. What they cannot do easily is reach me.


I did not invent anything, of course.

[SQLite](https://sqlite.org/copyright.html) is the most widely deployed database engine in the world. Its authors describe it as "open-source, not open-contribution". You can take SQLite and integrate it into your own software. You can even change it. You just cannot easily get its authors to take your changes.

What is new is that many projects are now doing it, and for a different reason. This year, several well-known projects changed their rules.

| Project | Who can submit code? | Stated reason |
|:--|:--|:--|
| [Ghostty](https://github.com/ghostty-org/ghostty/blob/main/CONTRIBUTING.md) | people vouched for by a maintainer | plausible but poor AI-generated contributions |
| [Ladybird](https://ladybird.org/posts/changing-how-we-develop-ladybird/) | the maintainers | security, responsibility for the code |
| [OpenAI Codex](https://github.com/openai/codex/blob/main/docs/contributing.md) | the team | reviewing can take longer than writing the fix |
| [Streamlit](https://github.com/streamlit/streamlit/blob/develop/CONTRIBUTING.md) | the maintainers | more pull requests than they can review |


I find the argument from Ladybird compelling. A large patch used to be evidence of a large effort. If you spent two weeks on a patch, you probably cared about the project. You would probably be there to fix the bugs later. We learned whom to trust by looking at their patches. But today a large patch might represent five minutes of work, so it tells me little about you.

There is a cost. I will probably miss great ideas. I might be making fewer new friends. 
I am closing the door on people who did good work. Some of my best collaborators first showed up with an unexpected pull request. The next one might not find a way in, and I will never know.

I do not have a good answer to this problem.