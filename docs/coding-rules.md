# Coding rules

- All program lines are in English: comments and all names. Texts for users of the application
  are written in English in the code and translated through the language catalogues (see
  architecture, Languages).
- Commit messages are in English.
- There are no history comments. What came before is in the version history.
- A comment describes how a solution works, never external reasons.
- A program file has at most 150 to 200 lines of code, not counting comments. Files with uniformly
  repeated content, such as language catalogues, are the exception.
- Formatting for humans: one statement per line where possible.
- A release fixes the layout of its database. A change of that layout comes with a migration in
  the program, which takes the database of every released version to the layout of the present
  one. Between two releases a layout may change freely; only the step from release to release is
  migrated.
