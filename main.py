#!/usr/bin/env python3
"""
Duplicate Image Finder
Tìm và hiển thị các ảnh duplicate trong thư mục
"""

import click
import os
from image_duplicate_finder import ImageDuplicateFinder


@click.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option('--verbose', '-v', is_flag=True, help='Hiển thị thông tin chi tiết')
@click.option('--output', '-o', type=click.Path(), help='Lưu kết quả ra file text')
@click.option('--preview', '-p', is_flag=True, help='Xem trước danh sách file sẽ bị xóa')
@click.option('--delete', '-d', is_flag=True, help='Xóa các file duplicate (giữ lại file đầu tiên)')
@click.option('--force', '-f', is_flag=True, help='Xóa mà không cần xác nhận')
def find_duplicates(directory, verbose, output, preview, delete, force):
    """
    Tìm các ảnh duplicate trong thư mục DIRECTORY.
    
    Ví dụ:
        python main.py /path/to/images
        python main.py /path/to/images --verbose
        python main.py /path/to/images -o results.txt
        python main.py /path/to/images -p  # Xem trước
        python main.py /path/to/images -d  # Xóa duplicate
        python main.py /path/to/images -d -f  # Xóa không cần xác nhận
    """
    directory = os.path.abspath(directory)
    
    if verbose:
        print(f"Đang tìm duplicate images trong: {directory}")
    
    try:
        # Khởi tạo finder
        finder = ImageDuplicateFinder(directory)
        
        # Tìm duplicates
        duplicates = finder.find_duplicates()
        
        # In kết quả ra console
        finder.print_duplicates(duplicates)
        
        # Lưu kết quả ra file nếu có yêu cầu
        if output:
            finder.save_duplicates_to_file(duplicates, output)
            click.echo(f"\nKết quả đã được lưu vào file: {output}")
        
        # Xem trước danh sách file sẽ bị xóa
        if preview:
            preview_info = finder.preview_deletion(duplicates)
            click.echo(f"\n=== XEM TRƯỚC XÓA DUPLICATE ===")
            click.echo(f"Số file sẽ bị xóa: {preview_info['total_files']}")
            click.echo(f"Dung lượng sẽ tiết kiệm: {preview_info['total_size_mb']:.2f} MB")
            click.echo(f"Số nhóm bị ảnh hưởng: {preview_info['groups_affected']}")
            click.echo(f"\nDanh sách file sẽ bị xóa:")
            for i, file_path in enumerate(preview_info['files_to_delete'][:10], 1):
                click.echo(f"  {i}. {file_path}")
            if len(preview_info['files_to_delete']) > 10:
                click.echo(f"  ... và {len(preview_info['files_to_delete']) - 10} file khác")
        
        # Xóa duplicate
        if delete:
            if not duplicates:
                click.echo("Không có file duplicate nào để xóa!")
                return 0
            
            preview_info = finder.preview_deletion(duplicates)
            
            if not force:
                click.echo(f"\n=== XÁC NHẬN XÓA DUPLICATE ===")
                click.echo(f"Số file sẽ bị xóa: {preview_info['total_files']}")
                click.echo(f"Dung lượng sẽ tiết kiệm: {preview_info['total_size_mb']:.2f} MB")
                click.echo(f"Số nhóm bị ảnh hưởng: {preview_info['groups_affected']}")
                
                confirm = click.confirm("\nBạn có chắc chắn muốn xóa các file duplicate này?")
                if not confirm:
                    click.echo("Đã hủy thao tác xóa.")
                    return 0
            
            # Thực hiện xóa
            result = finder.delete_duplicates(duplicates)
            
            click.echo(f"\n=== KẾT QUẢ XÓA DUPLICATE ===")
            click.echo(f"Đã xóa thành công: {result['deleted']} files")
            click.echo(f"Dung lượng đã tiết kiệm: {result['saved_mb']:.2f} MB")
            click.echo(f"Backup log: {result['backup_file']}")
            
            if result['errors']:
                click.echo(f"\nLỗi xảy ra ({len(result['errors'])} lỗi):")
                for error in result['errors'][:5]:
                    click.echo(f"  - {error}")
                if len(result['errors']) > 5:
                    click.echo(f"  ... và {len(result['errors']) - 5} lỗi khác")
        
    except Exception as e:
        click.echo(f"Lỗi: {e}", err=True)
        return 1
    
    return 0


if __name__ == '__main__':
    find_duplicates() 