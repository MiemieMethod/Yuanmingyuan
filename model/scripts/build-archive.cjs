const path=require('node:path');
const root=path.resolve(__dirname,'..');
const base=path.join(root,'tmp/ref');
const esbuild=require(path.join(base,'node_modules/esbuild'));
esbuild.buildSync({
  entryPoints:[path.join(root,'archivox.ts')],
  bundle:true,
  target:'node20',
  format:'cjs',
  platform:'node',
  outfile:path.join(root,'tmp/archivox.cjs'),
  nodePaths:[path.join(base,'node_modules')],
  alias:Object.fromEntries(Object.entries({
    '@voxel/project-file/v6Records':'project-file/src/v6Records.ts',
    '@voxel/core/renderProtocol':'core/src/renderProtocol.ts',
    '@voxel-studio/schematic/nbt-limits':'schematic/src/nbt-limits.ts',
    '@voxel-studio/schematic/nbt':'schematic/src/exchange-common.ts',
  }).map(([a,b])=>[a,path.join(base,'packages',b)]))
});
