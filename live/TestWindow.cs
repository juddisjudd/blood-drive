using System;
using System.Drawing;
using System.IO;
using System.Text;
using System.Windows.Forms;

static class TestWindow
{
    static int counted, deleted;
    static TextBox box, secret;
    static string path;

    static void Save(object sender, EventArgs e)
    {
        string text = Convert.ToBase64String(Encoding.UTF8.GetBytes(box.Text));
        File.WriteAllText(path, counted + "\n" + deleted + "\n" + text + "\n" + secret.Text.Length);
    }

    static Button Add(Form form, string text, int x, EventHandler click)
    {
        var b = new Button { Text = text, Left = x, Top = 90, Width = 120, Height = 40 };
        b.Click += click;
        form.Controls.Add(b);
        return b;
    }

    [STAThread]
    static void Main(string[] args)
    {
        path = args[0];
        Application.EnableVisualStyles();
        var form = new Form
        {
            Text = args[1], Width = 520, Height = 260, TopMost = true,
            StartPosition = FormStartPosition.Manual, Location = new Point(int.Parse(args[2]), 300), BackColor = Color.SteelBlue,
        };
        box = new TextBox { Left = 20, Top = 20, Width = 220, AccessibleName = "Notes" };
        secret = new TextBox { Left = 260, Top = 20, Width = 220, AccessibleName = "Secret", UseSystemPasswordChar = true };
        form.Controls.Add(box);
        form.Controls.Add(secret);
        box.TextChanged += Save;
        secret.TextChanged += Save;
        Add(form, "Count", 20, (s, e) => { counted++; Save(s, e); });
        Add(form, "Delete", 160, (s, e) => { deleted++; Save(s, e); });
        form.Shown += Save;
        Application.Run(form);
    }
}
