# JSCI Carton Sticker Generator ONE

JSCI Carton Sticker Generator ONE is a Windows desktop app for garment packing teams. It turns order, item, size, and carton details into barcode labels for printing.

## Sticker editor

[![Boys sticker editor with carton details, EUR and UK size tabs, and a live label preview](boys-sticker-editor.png)](boys-sticker-editor.png)

*Boys sticker for a fictional order. The preview updates as the operator enters item details, carton numbers, weight, and pieces per box.*

[![Girls sticker editor with FR/CH, DE/NL/RU, and UK sizes and a live label preview](girls-sticker-editor.png)](girls-sticker-editor.png)

*Girls sticker for the same fictional order, with three regional size columns and a set count per box.*

## From order to print

1. Start a new order or reopen a saved one by order and reference number.
2. Choose the Boys or Girls group, fill in its size tabs, and add custom size pages as needed.
3. Save the order locally and export the selected group as a PDF. Each sticker occupies one 7.5 × 10 inch page.

Item and order IDs can appear as Code 39 barcodes. The app uses Python and Tkinter for the editor, SQLite for saved orders, and ReportLab for PDF export.

## Demo source code

These selected examples come from the desktop app. The full application, dependency files, and build configuration are private.

- [Sticker editor](demo%20source%20code/editor/ui.py) builds the Boys and Girls forms, reads the size and packing fields, and refreshes the preview as the operator types.
- [PDF and preview rendering](demo%20source%20code/rendering/pdf_generator.py) uses the same page drawing code for the on-screen preview and the printable PDF, including barcode placement and carton details.
