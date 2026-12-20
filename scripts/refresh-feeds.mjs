// Keep the repository's existing GitHub Pages job and run the feed tests before updating.
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../',import.meta.url));
for (const file of ['test_feeds.py','feeds.py']) {
  execFileSync('python3',['scripts/'+file],{stdio:'inherit',cwd:root});
}
