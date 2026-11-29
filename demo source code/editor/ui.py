from __future__ import annotations


class StickerPageEditor:
    def __init__(
        self,
        parent: ttk.Notebook,
        page: StickerPage,
        on_change,
        on_delete,
        on_copy_previous,
        can_copy_previous: bool,
    ) -> None:
        self.notebook = parent
        self.page = page
        self.on_change = on_change
        self.on_delete = on_delete
        self.on_copy_previous = on_copy_previous
        self.can_copy_previous = can_copy_previous
        self._preview_job: str | None = None

        self.frame = ttk.Frame(parent, padding=14)
        self.frame.columnconfigure(0, weight=1)
        self.frame.columnconfigure(1, weight=1)
        self.frame.rowconfigure(0, weight=1)

        self.form = ttk.Frame(self.frame, padding=(8, 4, 22, 4))
        self.form.grid(row=0, column=0, sticky="nsew")
        self.form.columnconfigure(1, weight=1)

        preview_panel = ttk.Frame(self.frame, padding=(20, 8))
        preview_panel.grid(row=0, column=1, sticky="nsew")
        preview_panel.columnconfigure(0, weight=1)
        preview_panel.rowconfigure(1, weight=1)
        ttk.Label(
            preview_panel, text="Sticker preview", style="Section.TLabel"
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.preview = tk.Canvas(
            preview_panel,
            width=PREVIEW_WIDTH,
            height=round(PREVIEW_WIDTH * PAGE_HEIGHT / PAGE_WIDTH),
            bg=SURFACE,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        self.preview.grid(row=1, column=0, sticky="n")
        self._preview_item = self.preview.create_image(1, 1, anchor="nw")
        self._preview_photo: ImageTk.PhotoImage | None = None

        self.variables = {
            "title": tk.StringVar(value=page.title),
            "item_id": tk.StringVar(value=page.item_id),
            "item_code": tk.StringVar(value=page.item_code),
            "eur_size": tk.StringVar(value=page.eur_size),
            "uk_size": tk.StringVar(value=page.uk_size),
            "third_size": tk.StringVar(value=page.third_size),
            "barcode_order_id": tk.StringVar(value=page.barcode_order_id),
            "box_number": tk.StringVar(value=page.box_number),
            "total_boxes": tk.StringVar(value=page.total_boxes),
            "weight_kg": tk.StringVar(value=page.weight_kg),
            "pack_type": tk.StringVar(value=page.pack_type),
            "pack_quantity": tk.StringVar(value=page.pack_quantity),
        }
        for variable in self.variables.values():
            variable.trace_add("write", self._field_changed)

        self._build_form()
        self.redraw_preview()

    def _build_form(self) -> None:
        ttk.Label(self.form, text="Sticker fields", style="Section.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 12)
        )
        row = 1
        row = self._add_entry(
            row, "Title", "title", allow_copy_previous=True
        )
        row = self._add_entry(
            row, "Item ID", "item_id", allow_copy_previous=True
        )
        row = self._add_entry(
            row, "Item Code", "item_code", allow_copy_previous=True
        )

        ttk.Label(self.form, text="COO").grid(
            row=row, column=0, sticky="w", padx=(0, 14), pady=5
        )
        ttk.Label(self.form, text="BD", style="StaticValue.TLabel").grid(
            row=row, column=1, sticky="ew", pady=5
        )
        row += 1

        size_state = "normal" if self.page.is_custom else "readonly"
        if self.page.audience == AUDIENCE_GIRLS:
            row = self._add_entry(row, "FR/CH Size", "eur_size", state=size_state)
            row = self._add_entry(
                row, "DE/NL/RU Size", "uk_size", state=size_state
            )
            row = self._add_entry(row, "UK Size", "third_size", state=size_state)
        else:
            row = self._add_entry(row, "EUR Size", "eur_size", state=size_state)
            row = self._add_entry(row, "UK Size", "uk_size", state=size_state)
        row = self._add_entry(row, "Order ID", "barcode_order_id")
        row = self._add_entry(row, "Box #", "box_number")
        row = self._add_entry(
            row, "Nb Total Boxes", "total_boxes", allow_copy_previous=True
        )
        row = self._add_entry(row, "Weight (kg)", "weight_kg")

        ttk.Label(self.form, text="Packing").grid(
            row=row, column=0, sticky="w", padx=(0, 14), pady=6
        )
        pack_frame = ttk.Frame(self.form)
        pack_frame.grid(row=row, column=1, sticky="ew", pady=6)
        ttk.Radiobutton(
            pack_frame,
            text="Pieces/box",
            variable=self.variables["pack_type"],
            value=PACK_PIECES,
            style="Packing.TRadiobutton",
        ).pack(side="left")
        ttk.Radiobutton(
            pack_frame,
            text="Set/box",
            variable=self.variables["pack_type"],
            value=PACK_SET,
            style="Packing.TRadiobutton",
        ).pack(side="left", padx=(18, 0))
        row += 1
        row = self._add_entry(row, "Packing Quantity", "pack_quantity")

        if self.page.is_custom:
            ttk.Button(
                self.form,
                text="Delete Custom Page",
                command=lambda: self.on_delete(self),
                style="Danger.TButton",
            ).grid(row=row, column=0, columnspan=2, sticky="w", pady=(16, 0))

    def _add_entry(
        self,
        row: int,
        label: str,
        key: str,
        state: str = "normal",
        allow_copy_previous: bool = False,
    ) -> int:
        ttk.Label(self.form, text=label).grid(
            row=row, column=0, sticky="w", padx=(0, 14), pady=5
        )
        entry = ttk.Entry(
            self.form,
            textvariable=self.variables[key],
            justify="center",
            state=state,
        )
        entry.grid(row=row, column=1, sticky="ew", pady=5)
        if allow_copy_previous:
            ttk.Button(
                self.form,
                text="Prev",
                width=4,
                command=lambda field=key: self.on_copy_previous(
                    self, field
                ),
                state="normal" if self.can_copy_previous else "disabled",
                style="CopyPrevious.TButton",
            ).grid(row=row, column=2, sticky="e", padx=(7, 0), pady=5)
        return row + 1

    def to_model(self, position: int) -> StickerPage:
        eur_size = self.variables["eur_size"].get().strip()
        uk_size = self.variables["uk_size"].get().strip()
        third_size = self.variables["third_size"].get().strip()
        if self.page.is_custom:
            placeholders = (
                ("FR/CH", "DE/NL/RU", "UK")
                if self.page.audience == AUDIENCE_GIRLS
                else ("EUR", "UK")
            )
            values = (eur_size, uk_size, third_size)
            tab_name = " / ".join(
                value or placeholders[index]
                for index, value in enumerate(values[: len(placeholders)])
            )
        else:
            tab_name = self.page.tab_name
        return StickerPage(
            position=position,
            tab_name=tab_name,
            is_custom=self.page.is_custom,
            audience=self.page.audience,
            title=self.variables["title"].get(),
            item_id=self.variables["item_id"].get(),
            item_code=self.variables["item_code"].get(),
            eur_size=eur_size,
            uk_size=uk_size,
            third_size=third_size,
            barcode_order_id=self.variables["barcode_order_id"].get(),
            box_number=self.variables["box_number"].get(),
            total_boxes=self.variables["total_boxes"].get(),
            weight_kg=self.variables["weight_kg"].get(),
            pack_type=self.variables["pack_type"].get(),
            pack_quantity=self.variables["pack_quantity"].get(),
        )

    def _field_changed(self, *_args) -> None:
        if self.page.is_custom:
            eur_size = self.variables["eur_size"].get().strip() or "EUR"
            uk_size = self.variables["uk_size"].get().strip() or "UK"
            if self.page.audience == AUDIENCE_GIRLS:
                third_size = self.variables["third_size"].get().strip() or "UK"
                eur_size = (
                    self.variables["eur_size"].get().strip() or "FR/CH"
                )
                uk_size = (
                    self.variables["uk_size"].get().strip() or "DE/NL/RU"
                )
                tab_name = f"{eur_size} / {uk_size} / {third_size}"
            else:
                tab_name = f"{eur_size} / {uk_size}"
            self.notebook.tab(self.frame, text=tab_name)
        self.on_change()
        if self._preview_job is not None:
            self.frame.after_cancel(self._preview_job)
        self._preview_job = self.frame.after(80, self.redraw_preview)

    def redraw_preview(self) -> None:
        self._preview_job = None
        page = self.to_model(self.page.position)
        image = render_sticker_preview(page, PREVIEW_WIDTH)
        self._preview_photo = ImageTk.PhotoImage(image, master=self.preview)
        self.preview.itemconfigure(self._preview_item, image=self._preview_photo)

    def destroy(self) -> None:
        if self._preview_job is not None:
            self.frame.after_cancel(self._preview_job)
        self.frame.destroy()


# This file is a demo excerpt. The remaining implementation is private and cannot be shared here.
