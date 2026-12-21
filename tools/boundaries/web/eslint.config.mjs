import parser from '@typescript-eslint/parser';
import imports from 'eslint-plugin-import';

// Caliper JS exposes the elements, client and protocol through index.ts.
// The notebook entry points use the same interface. The views, WebAssembly
// bridge and generated tables serve both the elements and the viewer page.
const elements = [
  'index.ts', 'element.ts', 'controls.ts', 'client', 'protocol',
  'widget.ts', 'controls-widget.ts',
];
const shared = [
  'views', 'wasm.ts', 'codes.gen.ts', 'env.gen.ts', 'names.gen.ts', 'versions.gen.ts',
];

export default [{
  files: ['web/src/**/*.ts'],
  languageOptions: { parser },
  plugins: { import: imports },
  // Source imports use .js specifiers for .ts files. The node resolver
  // alone would leave those paths unchecked.
  settings: { 'import/resolver': { typescript: true } },
  rules: {
    'import/no-restricted-paths': ['error', {
      basePath: 'web/src',
      zones: [{ target: elements, from: '.', except: [...elements, ...shared] }],
    }],
  },
}];
