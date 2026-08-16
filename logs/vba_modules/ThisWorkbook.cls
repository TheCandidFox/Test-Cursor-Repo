Attribute VB_Name = "ThisWorkbook"
Attribute VB_Base = "0{00020819-0000-0000-C000-000000000046}"
Attribute VB_GlobalNameSpace = False
Attribute VB_Creatable = False
Attribute VB_PredeclaredId = True
Attribute VB_Exposed = True
Attribute VB_TemplateDerived = False
Attribute VB_Customizable = True
Private Sub Workbook_Open()
'Declare Variables
    Set wb = ActiveWorkbook
    
    Set ws3 = wb.Worksheets("Validation Recap")
    Set tblVal_Ext = ws3.ListObjects("tbl_validation_ext")
    
'Clear out your existing Validation Recap records
    With tblVal_Ext.DataBodyRange
        If .Rows.Count > 1 Then .Offset(1, 0).Resize(.Rows.Count - 1, .Columns.Count).Rows.Delete
        .Rows(1).ClearContents
    End With
End Sub

Private Sub Workbook_SheetSelectionChange(ByVal ws As Object, ByVal Target As Range)

'Dim lc, c As Integer
Dim strVer As String

Set ws = ActiveWorkbook.ActiveSheet

'Set to "DEV" to prevent change events if desired
    strVer = ""

'Do not run anything for RX Pharmacy (handled separately)
    If Left(ws.CodeName, 2) = "RX" Then Exit Sub
    
'If you are in DEV, just unprotect the sheet
    If strVer = "DEV" Then
        UnProtect_IndividualSheet
        
'Otherwise, see what changes need to be made
    Else
        'Column Change:  ADD MORE
        If Target.Row = 2 Then
            If Target.Text = "Add More" Then
                Application.EnableEvents = False
                UnProtect_IndividualSheet
                    ColumnChange_Add
                Protect_IndividualSheet
                Application.EnableEvents = True
            End If
        End If
            
        'Column Change:  DELETE
        If Target.Row = 2 Then
            If Target.Text = "Delete" Then
                Application.EnableEvents = False
                UnProtect_IndividualSheet
                    ColumnChange_Delete
                Protect_IndividualSheet
                Application.EnableEvents = True
            End If
        End If
    End If

End Sub
