# 🐞 What went wrong on the way

Real defects of this project. Before each one was found, everything looked fine.

## In choosing stories

<table>
<tr><th width="180" align="left">Defect</th><th width="330" align="left">How it was found</th><th width="330" align="left">What changed</th></tr>
<tr><td><i>"A New A.I. Find in a 1968 Photo from Space"</i> was not an AI story</td><td>reading 499 real titles</td><td><code>A.I.</code> is a keyword too</td></tr>
<tr><td><code>open source</code> did not find <i>Open-source</i>, although three titles had it</td><td>the keyword report showed a 0 that made no sense</td><td>a space in a keyword also matches a hyphen</td></tr>
<tr><td><code>backdoor</code> did not find <i>backdoored</i></td><td>comparing two ways of searching</td><td>both forms are in the list</td></tr>
<tr><td>The same link appeared twice when two people had posted it</td><td>two pairs among 499 stories</td><td>a link is shown once</td></tr>
<tr><td>AI filled seven of nine places</td><td><a href="EXPERIMENTS.md#why-not-simply-send-the-stories-with-the-most-points">an experiment</a></td><td>every topic has its own places</td></tr>
</table>

## In running every morning

<table>
<tr><th width="180" align="left">Defect</th><th width="330" align="left">How it was found</th><th width="330" align="left">What changed</th></tr>
<tr><td>The morning runs came in the afternoon</td><td>the list of runs, <a href="EXPERIMENTS.md#how-late-does-github-start-a-planned-run">seven hours late</a></td><td>more attempts</td></tr>
<tr><td>More attempts did not help</td><td>five days of runs: GitHub started two of eleven, one before 6:00 and one after noon</td><td>the digest may be sent from 3:00 on, without a sound</td></tr>
<tr><td>One story that failed to load stopped the whole digest</td><td>asking what happens if one of 150 downloads fails</td><td>that story is skipped, and the log says so</td></tr>
<tr><td>A damaged memory file stopped every later run</td><td>cutting the file in half on purpose</td><td>it starts again with an empty memory</td></tr>
<tr><td>A misspelled setting ended in a Python error message</td><td>misspelling one on purpose</td><td>the message names the setting</td></tr>
<tr><td>The daily memory commits would have made a robot a contributor</td><td>reading the first workflow again</td><td>the memory has <a href="DECISIONS.md#5-the-memory-lives-on-its-own-branch">its own branch</a></td></tr>
</table>

## In measuring

<table>
<tr><th width="180" align="left">Defect</th><th width="330" align="left">How it was found</th><th width="330" align="left">What changed</th></tr>
<tr><td>The first version of the keyword experiment reported 39 hidden words instead of 42</td><td>the printed list was longer than the number</td><td>hidden words are counted one by one, not by subtracting two totals</td></tr>
<tr><td>One line of the dashboard worked on Python 3.13 and not on 3.11</td><td>the style check, before it was committed</td><td>the tests run on both versions</td></tr>
</table>
