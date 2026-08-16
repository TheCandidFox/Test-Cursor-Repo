Attribute VB_Name = "Protection"
Sub Protect_AllSheets()

    Dim ws As Worksheet
    
    Application.ScreenUpdating = False
        For Each ws In ThisWorkbook.Worksheets
            If Left(ws.CodeName, 5) = "Sheet" Then
                With ws
                    'Unprotect Everything
                        .Unprotect Password:="woofwoof"
                        .Cells.Locked = False
                    'Lock your Header Rows
                        .Rows("1:4").Locked = True
                    'Lock Your Formulas
                        .Cells.SpecialCells(xlCellTypeFormulas).Locked = True
                        .Cells.SpecialCells(xlCellTypeFormulas).FormulaHidden = True
                    
                    'Reprotect the Sheet
                        .Protect _
                            Password:="woofwoof", _
                            AllowFormattingCells:=True
                End With
            End If
        Next ws
    Application.ScreenUpdating = True

End Sub

Sub Protect_IndividualSheet()

    Dim ws As Worksheet
    
    Set ws = ThisWorkbook.ActiveSheet
    
    Application.ScreenUpdating = False
        With ws
            'Unprotect Everything
                .Unprotect Password:="woofwoof"
                .Cells.Locked = False
            'Lock your Header Rows
                .Rows("1:4").Locked = True
            'Lock Your Formulas
                .Cells.SpecialCells(xlCellTypeFormulas).Locked = True
                .Cells.SpecialCells(xlCellTypeFormulas).FormulaHidden = True
            
            'Reprotect the Sheet
                .Protect _
                    Password:="woofwoof", _
                    AllowFormattingCells:=True
        End With
    Application.ScreenUpdating = True

End Sub

Sub UnProtect_IndividualSheet()

    Dim ws As Worksheet
    
    Set ws = ThisWorkbook.ActiveSheet
    
    Application.ScreenUpdating = False
        With ws
            'Unprotect Everything
                .Unprotect Password:="woofwoof"
                .Cells.Locked = False
        End With
    Application.ScreenUpdating = True

End Sub

Sub UnProtect_AllSheets()

    Dim ws As Worksheet
    
    Application.ScreenUpdating = False
        For Each ws In ThisWorkbook.Worksheets
            If Left(ws.CodeName, 5) = "Sheet" Then
                With ws
                    'Unprotect Everything
                        .Unprotect Password:="woofwoof"
                        .Cells.Locked = False
                End With
            End If
        Next ws
    Application.ScreenUpdating = True

End Sub


