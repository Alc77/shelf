# Messages

## 1. Getting started
We have a small tiny command line app. The user raises an issue. Get info about the app. Then read the issue and suggest the decision. Don't implement nothing on this stage.

## 2. Deciding
I asked the user and she explained that she keeps the duplicated books by purpose: she wants to re-read them, and they should be counted as any other book. What this will change in our conclusions?
About order in case of the same waiting time. The user describes it as batch copying from notebook. In her case the book lowest in the Shelf list is the one that's been waiting the longest. But she will be happy if that books will be sorted alphabetically by name. Write me hand-offs for these two options.

## 3. Correcting the plan
Create a plan for option B but with a small change: before the comparison by str.casefold() it should strip leading articles.
The plan.md is my file, I fill it on my own. Rollback changes in it and create a separate file.
rename next_book.py to next.py, as the command is named 'next'

## 4. The order to build
implement the plan from option-b-plan.md. At first write the tests, run them and show me how they fail. Then write the code and run the whole suite with python3 -m unittest. Show me output.