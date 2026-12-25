# Starter prompts

Copy a prompt, paste it into an AI assistant, and it will help you install
`gfa` or get a first result.

- A **coding agent**, such as Claude Code, Codex or Cursor, runs the commands
  for you.
- A **chat assistant**, such as ChatGPT, tells you what to type. You paste back
  what your computer prints.

Assistants make mistakes. Each prompt asks for the package's own output, and
each section below says what that output should contain, so you can check it
yourself.

## Install with a coding agent

For anyone who already uses a coding agent.

```text
Install the Python package geometric-function-atlas from PyPI and check that
it works. It provides a command called gfa for geometric function theory.

1. Create a virtual environment here, in a folder called gfa-env, with Python
   3.10 or newer. Do not install anything into my system Python.
2. In that environment, run:
   python -m pip install geometric-function-atlas
3. In that environment, run these and show me what they print:
   gfa --version
   gfa walkthrough
   gfa fekete-szego exponential --mu 0

The last command should print "value_exact: 3/4". It means that every
normalized f with z f'(z)/f(z) subordinate to e^z satisfies |a3| <= 3/4.

If a step fails, show me the error and ask before trying another way. If there
is no suitable Python, offer me the installer described at
https://prasanna28devadiga.github.io/geometric-function-atlas/getting-started/#install

Report only what the commands print, not results from memory. Finish with the
exact command I should type to use gfa in a new terminal.
```

You should see a version number and `value_exact: 3/4`.

## Install with a chat assistant

For Windows, macOS or Linux. You do not need Python or any experience with a
terminal.

```text
Help me install gfa, the command-line program of the Geometric Function Atlas,
a mathematics package. You cannot run commands on my computer, and I may never
have used a terminal.

First ask whether I use Windows, macOS or Linux. Then give me one step at a
time, and wait until I paste what I see before giving the next one.

Step 1. Tell me how to open PowerShell (Windows) or Terminal (macOS, Linux).

Step 2. Give me the install command for my system, exactly as written here.
Windows:
irm https://raw.githubusercontent.com/Prasanna28Devadiga/geometric-function-atlas/main/scripts/install.ps1 | iex
macOS or Linux:
curl --proto '=https' --tlsv1.2 -LsSf https://raw.githubusercontent.com/Prasanna28Devadiga/geometric-function-atlas/main/scripts/install.sh | sh
It downloads its own copy of Python. When it works, it prints "GFA is ready."

Step 3. Ask me to close that window, open a new one, and run:
gfa --version

Step 4. Ask me to run:
gfa fekete-szego exponential --mu 0
The output should include "value_exact: 3/4".

Do not say a step worked until I have pasted output that shows it. If I paste
an error, explain it in plain words and suggest one fix at a time. If you are
not sure of the cause, say so. I can also ask for help at
https://github.com/Prasanna28Devadiga/geometric-function-atlas/issues
```

You should see `GFA is ready.` after step 2 and `value_exact: 3/4` after step 4.

## Look up a known bound and its source

For a first result once `gfa` is installed. Use either kind of assistant.

```text
Use the gfa command (Geometric Function Atlas) to look up a known sharp bound
and its source. If you cannot run commands on my computer, ask me to run each
one and paste all of the output. Never invent output.

1. Run this to list the built-in classes. Each line is a name and its phi(z).
   gfa generators
2. Run this for the class "exponential", phi(z) = e^z, and mu = 0:
   gfa fekete-szego exponential --mu=0 --json

The bound is for |a3 - mu a2^2|, over normalized functions
f(z) = z + a2 z^2 + a3 z^3 + ... with z f'(z)/f(z) subordinate to phi(z).

From the output of step 2, tell me:
- the bound (value_exact);
- the assumptions, in ordinary mathematical language;
- the evidence_status;
- the source_references, copied exactly. Do not add a title, page or theorem
  number that is not printed there.

Then ask which class and mu I want next. Write mu as an integer or a fraction,
such as --mu=1/2 or --mu=-1/2. Decimals are rejected.
```

You should see the bound `3/4`, with Mendiratta, Nagpal & Ravichandran (2015)
and Ma and Minda as the sources.

## Check a claim

For testing a statement from a paper, a draft or an assistant. Replace the
claim with your own.

```text
Check this claim with the gfa command (Geometric Function Atlas). If you
cannot run commands on my computer, ask me to run each one and paste all of
the output. Never invent output.

CLAIM: f(z) = z + z^2 is starlike in the unit disk.

Choose the command that fits the claim and change its values to match.

A. f(z) = z + a2 z^2 + a3 z^3 + ... is starlike or convex:
   gfa verify --coefficients=1 --property starlike --max-cost rigorous
   The list is a2,a3,... and here a2 = 1. If f has infinitely many terms, add
   --truncation; the package can then give only a numerical test.
B. f is univalent:
   gfa verify --coefficients=1/4 --property univalent --max-cost symbolic
C. A bound on |a3 - mu a2^2| for functions in a built-in class:
   gfa fekete-szego exponential --mu=1/2
   Write mu as an integer or a fraction. For the class names, run:
   gfa generators

Show me the command and its full output. Then tell me whether the claim is
proved, disproved or not settled, using these meanings:
- PROVEN: proved.
- CERTIFIED CRITERION VIOLATION: for A, disproved.
- NO CERTIFIED VIOLATION, PASSES SCREEN or SUFFICIENT CONDITION FAILS: not
  settled.
- value_exact in C: the sharp bound under the package's stated assumptions.

If gfa cannot check the claim, say so. Put any reasoning of your own under the
heading "Not from the package".
```

For the claim in the prompt you should see `CERTIFIED CRITERION VIOLATION`: the
function is not starlike.

## Look up or check an inclusion radius

For the largest $r$ such that $f(rz)/r$ lies in the target class for every $f$
in the source class. Replace the classes and the claimed radius.

```text
Use the gfa command (Geometric Function Atlas) to look up an inclusion radius.
If you cannot run commands on my computer, ask me to run each one and paste
all of the output. Never invent output.

SOURCE CLASS: phi(z) = 1 + sin z
TARGET CLASS: phi(z) = 2/(1 + e^(-z))
CLAIMED RADIUS (or "none"): 0.4804

1. Find the package's names for the two classes. If no formula matches, stop
   and tell me.
   gfa generators
2. Look up the radius. Keep the order: source to target and target to source
   are different questions.
   gfa radii --source sine --target sigmoid
   If this prints nothing, the package has no entry for the pair. Say so, and
   do not give me a radius from memory.
3. Ask the package to check its stored proof, if it has one:
   gfa verify-radius-certificate sine sigmoid
4. Get the decimal value, assumptions and sources:
   gfa radius sine sigmoid --json

Tell me:
- the radius, the status in square brackets and the sentence under it, word
  for word. If the status is audit_required, the package does not count the
  value as a result;
- what step 3 printed. PROVEN means the package's listed checks passed under
  its stated assumptions. NOT REPLAYABLE or SYMBOLIC REPLAY ONLY means it has
  no complete check for this pair, not that the value is wrong;
- whether my claimed radius agrees with value_decimal;
- the source_references, copied exactly.
```

You should see `asin((E-1)/(E+1))`, about 0.48038, and `PROVEN`. Here `E` is the
number $e$.

## Go further

The [research workflows](workflows/README.md) work through complete problems, and
the [result contract](RESULT_CONTRACT.md) defines the evidence labels.
