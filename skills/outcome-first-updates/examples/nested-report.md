# Example reply (synthetic)

I will move the nightly export to the new bucket and list every failure. I will not delete the old bucket.

- Export move: done, one failure open
  - Job now writes to new bucket
  - Last night: 41 of 42 files written
  - One failure: orders file, schema mismatch
    - New bucket rejects unknown columns
    - Old bucket still holds that file
- Decision for you, by Fri 6 Mar
  - Allow the extra column, or drop it
  - Default if no answer: drop it
- Not done
  - Old bucket not deleted, as agreed
- Files
  - docs/export-move-2026-03-04.md
