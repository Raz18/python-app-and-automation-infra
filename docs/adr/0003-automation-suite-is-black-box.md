# The automation suite is black-box

`automation/` never imports code from `server/`. It talks to the running system over HTTP and the browser only, and takes its API models from the published OpenAPI spec. Sharing the server's Pydantic classes directly would be less work, but tests would then pass whenever server and tests agreed with each other, even if the real contract had broken. The main app also has no test-only endpoints; tests create their own data through the public API.
