// Generate in place because the existing Pages workflow publishes the repository root.
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../',import.meta.url));
for(const file of ['build.py','check.py']) {
  execFileSync('python3',['scripts/'+file,'--in-place'],{stdio:'inherit',cwd:root});
}
