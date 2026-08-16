Attribute VB_Name = "ColumnChange"
Sub ColumnChange_Delete()

'On Error GoTo SomethingHappened:

Set Sh = ActiveWorkbook.ActiveSheet

Sh.Unprotect Password:=pass

Application.DisplayAlerts = False
Application.ScreenUpdating = False
Application.EnableEvents = False

lc = Sh.Cells(4, Sh.Columns.Count).End(xlToLeft).Column
lc = Sh.Rows(4).Find(What:="*", SearchDirection:=xlPrevious).Column

lr = Sh.UsedRange.SpecialCells(xlCellTypeLastCell).Row

r = ActiveCell.Row
c = ActiveCell.Column

Dim fCol As Long
Dim tCol As Long

'/Findrange of column to delete
    fCol = c
    tCol = c

'Dim rng1v As Range
Set rng1 = Range(Sh.Columns(fCol), Sh.Columns(tCol))
'Set rng1v = Range(vd.Columns(fCol), vd.Columns(tCol))

'/Check if section has any data
lr = rng1.Find(What:="*", SearchDirection:=xlPrevious).Row

'/Delete section
rng1.Delete
DoEvents
Sh.Cells(5, fCol - 1).Select

'/Add border to last column
lc = Sh.Rows(4).Find(What:="*", SearchDirection:=xlPrevious).Column
Set rng1 = Range(Sh.Cells(1, lc + 1), Sh.Cells(4, lc + 1))
rng1.Borders(xlEdgeLeft).LineStyle = xlContinuous

'sh.protect Password:=pass
SomethingHappened:
Application.EnableEvents = True

End Sub


Sub ColumnChange_Add()

'On Error GoTo SomethingHappened:

Set Sh = ActiveWorkbook.ActiveSheet

Sh.Unprotect Password:=pass

Application.DisplayAlerts = False
Application.ScreenUpdating = False
Application.EnableEvents = False

lc = Sh.Cells(4, Sh.Columns.Count).End(xlToLeft).Column
lc = Sh.Rows(4).Find(What:="*", SearchDirection:=xlPrevious).Column

lr = Sh.UsedRange.SpecialCells(xlCellTypeLastCell).Row

r = ActiveCell.Row
c = ActiveCell.Column

Dim fCol As Long
Dim tCol As Long

'/Findrange of the replicable section
    fCol = c
    tCol = c

Dim tCol2 As Long

'/Replicate section
Range(Sh.Columns(fCol), Sh.Columns(tCol)).Copy
DoEvents

'/Insert at the end of already replicated attributes
For col = lc + 1 To tCol Step -1
    If Sh.Cells(4, col) = Sh.Cells(4, tCol) Then
        Sh.Columns(col + 1).Insert Shift:=xlToRight
        DoEvents
        tCol2 = col + 1
        Application.CutCopyMode = False
          
        Exit For
    End If
Next col

'/Find maximum #
Dim maxNr As Integer
Dim p As Long
Dim nr As Integer

maxNr = 0

'/Assign numbers
p = tCol + 1
maxNr = 2
While Sh.Cells(4, p) = Sh.Cells(4, tCol)
    
    If Sh.Cells(4, p) = Sh.Cells(4, tCol) Then
        
        Sh.Cells(3, p) = Sh.Cells(3, tCol) & " #" & maxNr
        
        maxNr = maxNr + 1
    End If
    p = p + 1
Wend

'/Add dots and "Delete"
'For col = tCol + 1 To tCol + (tCol - fCol + 1)
For col = tCol2 To tCol2 + (tCol - fCol)
    If Sh.Cells(2, col) = "" Then
        Sh.Cells(2, col) = "."
        vd.Cells(2, col) = "."
    
        Sh.Cells(2, col).Font.Name = "Calibri"
        Sh.Cells(2, col).Font.Size = 1
        
        vd.Cells(2, col).Font.Name = "Calibri"
        vd.Cells(2, col).Font.Size = 1
    
    End If

    '/Remove bolding from headings as fields no longer required
    Sh.Cells(3, col).Font.Bold = False
    Sh.Cells(4, col).Font.Bold = False
Next col

Sh.Cells(2, tCol2 + (tCol - fCol)) = "Delete"
''vd.Cells(3, tCol2 + (tCol - fCol)) = "Delete"

Sh.Cells(5, tCol2).Select

'/Clear column(s)
Set rng1 = Range(Sh.Columns(tCol2), Sh.Columns(tCol2 + (tCol - fCol)))

lr = rng1.Find(What:="*", SearchDirection:=xlPrevious).Row
lr = Sh.UsedRange.SpecialCells(xlCellTypeLastCell).Row

If lr < 5 Then
    lr = 5
End If
With Range(Sh.Cells(5, tCol2), Sh.Cells(lr, tCol2 + (tCol - fCol)))
    .ClearContents
    .ClearComments
End With

'/Fix merged heading in row 2
Sh.Cells(1, fCol).Select

Dim mCol2 As Long
Dim col3 As Long

mCol2 = ActiveCell.MergeArea.Columns.Count
col3 = ActiveCell.MergeArea.Column


If Sh.Cells(1, tCol2).MergeCells = True Then
    '/Everything is fine, nothing to do
    Sh.Cells(2, tCol2).Borders(xlEdgeLeft).LineStyle = xlNone
Else
    
    lc = Sh.Rows(4).Find(What:="*", SearchDirection:=xlPrevious).Column
    
    '/Special processing if in Nice To Have
    If Sh.Cells(1, col3) = "Nice to Have" Then
        Range(Sh.Cells(1, col3), Sh.Cells(1, lc)).MergeCells = False
        Range(Sh.Cells(1, col3), Sh.Cells(1, lc)).MergeCells = True
        
        Range(vd.Cells(1, col3), vd.Cells(1, lc)).MergeCells = False
        Range(vd.Cells(1, col3), vd.Cells(1, lc)).MergeCells = True
        
        '/Borders
        Range(Sh.Cells(1, col3), Sh.Cells(1, lc)).Borders(xlEdgeLeft).LineStyle = xlContinuous
        Range(Sh.Cells(1, col3), Sh.Cells(1, lc)).Borders(xlEdgeTop).LineStyle = xlContinuous
        Range(Sh.Cells(1, col3), Sh.Cells(1, lc)).Borders(xlEdgeBottom).LineStyle = xlContinuous
        Range(Sh.Cells(1, col3), Sh.Cells(1, lc)).Borders(xlEdgeRight).LineStyle = xlContinuous

    Else
        '/Not merged, all other cases, fix it
        For c = tCol2 + (tCol - fCol) To lc
            If Sh.Cells(1, c).MergeCells = True Then
                tCol = c - 1
                Exit For
            End If
        Next c
        
        Selection.MergeCells = False
        
        Range(Sh.Cells(1, col3), Sh.Cells(1, tCol)).MergeCells = True
    End If

End If

Sh.Unprotect Password:=pass
Sh.Cells.Locked = False
Sh.Rows("1:4").Locked = True

'sh.protect Password:=pass
Sh.EnableSelection = xlNoRestrictions
SomethingHappened:
Application.EnableEvents = True
End Sub

