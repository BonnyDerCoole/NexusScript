const vscode = require('vscode');
const { exec } = require('child_process');

function activate(context) {
  context.subscriptions.push(
    vscode.commands.registerCommand('nexuscript.run', () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) return;
      const file = editor.document.fileName;
      exec(`python3 "${file}"`, (err, stdout, stderr) => {
        const channel = vscode.window.createOutputChannel('NexusScript');
        channel.show(true);
        channel.appendLine(stdout || '');
        if (err) channel.appendLine(stderr || err.message);
      });
    })
  );
  context.subscriptions.push(
    vscode.commands.registerCommand('nexuscript.transpile', () => {
      vscode.window.showInformationMessage('Transpiler: nutze transpiler.py');
    })
  );
}

function deactivate() {}
module.exports = { activate, deactivate };
